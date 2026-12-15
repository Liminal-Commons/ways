"""Build the ways plugin's index, skills, session-start core and agent from the docs, their one holder.

Usage, from the root of a clone of the ways repository:
    uv run --project . python -X utf8 -I tools/plugin/build_plugin.py          (write them)
    uv run --project . python -X utf8 -I tools/plugin/build_plugin.py --check  (exit 1 if any is out of date)

Everything is built from what ways_index.py parses of the docs in ways/ and principles.md; nothing is written by hand:
- index.md: every way, grouped by doc, then by question: its moment, its question, what holds it, its doc and heading;
  then what each principle settles, the ways that serve none, and the smaller ways under each larger.
- each doc's skill, skills/<name>/SKILL.md: a description from the doc's *Read when:* line (refused over 400
  characters) and a body listing the doc's ways with moment and question.
- the core, hooks/core.md, printed into every session by the plugin's SessionStart hook: CORE_HEAD, the frame's
  sentence from principles.md, the ways listed in CORE as their *Answer:* only, then the short index by moment.
- the fresh-check agent, agents/fresh-check.md, from the lenses that recur in reviewing-and-landing.md, with the lens
  of a decision settled by two ways.
- the agent for a piece, agents/piece.md, from the common rules of delegating.md, *The brief*.
- the harnesses' packages, harnesses/<name>/ for Gemini CLI, Antigravity, Grok Build, Codex and opencode: a manifest, a
  hooks config calling bin/ways-hook, copies of the skills, the two agents (Codex's as TOML) and, where there is no
  import, an AGENTS.md with the core inlined; and Claude Code's hooks/hooks.json, which calls the same script.
Change the doc, then build again.

Narrowest readings, where the design is silent (also in the report of the piece): index.md lists each way as a wrapped
bullet, since a table's row cannot keep to 120 characters; the short index of the core is each doc's `*Read when:*`
line in its opening, cut to 14 words; the principle's list holds the ways that serve it directly.

The session's reading, where the design conflicts: its section 4 asks for descriptions shorter than before, built from
the *When:* phrases, and refused over 400 characters. Joined, the phrases of five docs come to 433 to 770 characters,
so the description is `<title>: the ways of working for this. Read when <the doc's *Read when:* line>`, which
sums up the moments of its ways; each way's own moment is in the skill's body and in index.md.
"""

import json
import re
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ways_index  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MAX_DESCRIPTION = 400
INDEX_WORDS = 14

# The ways that apply to every reply, so they are put in every session rather than read when an area calls for them
# (the design's section 4, ways 61 (a)): the doc and the heading of each, the heading as the design names it. *Messages*
# and *Asks* count as one way. This list is their one holder; the text is the docs'.
CORE = [
    ("ways/working-with-a-person.md", "Their words, exactly"),
    ("ways/working-with-a-person.md", "Questions are conversation"),
    ("ways/working-with-a-person.md", "Messages: short"),
    ("ways/working-with-a-person.md", "Asks go at the end, each naming its decision"),
    ("ways/writing.md", "Plain English"),
    ("ways/working-with-a-person.md", "Read the clock before any stamp"),
    ("ways/checks-before-changes.md", "Read the machine's rules first"),
    ("ways/reviewing-and-landing.md", "Commit by path, and push"),
]

# The agent built from a doc's list: the doc, its heading, and the first words of the item that opens the list, a
# bullet or a numbered step, in bold or not.
LENSES = ("ways/reviewing-and-landing.md", "A fresh check before a design goes to the person", "The lenses that recur")
# The agent for a piece is built the same way, from the common rules every brief would otherwise restate (CD2).
PIECE = ("ways/delegating.md", "The brief", "The common rules:")
# The lens the design adds (section 3); put last unless the doc's list already holds it.
EXTRA_LENS = "a decision settled by two ways ([the-record.md](the-record.md), *A decision reaches every doc*)"
EXTRA_LENS_KEY = "a decision settled by two ways"

CORE_HEAD = """# The ways of working, always on

This session follows the ways of working of Liminal-Commons/ways (in Claude Code, the `ways` plugin). The ways below
are put in every session; the index at the end names the doc to read at each other moment. A project's own STATE.md or
page of how a session works comes first for that project. Built by `tools/plugin/build_plugin.py`; never edit it by
hand.
"""


def fail(message):
    sys.exit(message)


def wrap_item(text, indent="- ", under="  "):
    return textwrap.fill(" ".join(text.split()), 120, initial_indent=indent, subsequent_indent=under,
                         break_on_hyphens=False, break_long_words=False)


def cut_words(text, count):
    words = text.split()
    return text if len(words) <= count else " ".join(words[:count]).rstrip(",;:") + "..."


def way_ref(way):
    return f"`{way.doc}`, *{way.name}*"


def phrase(text):
    return text.strip().rstrip(".")


# ---------------------------------------------------------------- the relations of the ways


class Whole:
    """The docs read, with each way's principle and larger way worked out."""

    def __init__(self, docs):
        self.docs = docs
        self.by_path = {d.path: d for d in docs}
        self.ways = [w for d in docs for w in d.ways]
        self.owner = {id(w): d for d in docs for w in d.ways}

    def named(self, way, field):
        """The way a field of the way links to, or None (none, the frame, or a link that does not resolve)."""
        item = way.get(field)
        link = ways_index.parse_link(item.text) if item and item.text else None
        if link is None:
            return None
        found = ways_index.find_target(self.by_path, self.owner[id(way)], link)
        return None if isinstance(found, str) else found

    def principles(self):
        """The ways of principles.md that serve the frame, in the order written."""
        doc = self.by_path.get("principles.md")
        if not doc:
            return []
        return [w for w in doc.ways if ways_index.serves_frame(w)]

    def serving(self, principle):
        return [w for w in self.ways if self.named(w, "Serves") is principle]

    def serving_none(self):
        return [w for w in self.ways if (w.text("Serves") or "").lower() == "none"]

    def within(self, larger):
        return [w for w in self.ways if self.named(w, "Within") is larger]


def load(root):
    docs = ways_index.load(root)
    if not docs:
        fail(f"{root}: no docs (ways/*.md, principles.md)")
    return docs, Whole(docs)


# ---------------------------------------------------------------- the skills


def skill(root, doc, harness=None):
    """The skill of a doc, as (path, text). In a harness's package (harness is its folder name) the pointer names the doc
    in the ways' clone, since a copy may be moved and a relative path would not hold."""
    if not doc.title:
        fail(f"{doc.path}: needs a '# ' title")
    when = ways_index.opening_read_when(doc)
    if not when:
        fail(f"{doc.path}: its opening needs a '*Read when:*' line, for its skill's description")
    description = f"{doc.title}: the ways of working for this. Read when {phrase(when)}."
    if len(description) > MAX_DESCRIPTION:
        fail(f"{doc.path}: its skill's description is {len(description)} characters, over {MAX_DESCRIPTION}; "
             "shorten its *Read when:* line")
    name = Path(doc.path).stem
    folded = textwrap.fill(description, 118, initial_indent="  ", subsequent_indent="  ", break_on_hyphens=False,
                           break_long_words=False)
    place = (f"two folders up from this skill's own folder (`../../{doc.path}`)" if harness is None else
             "in the ways' clone (the folder the session's start names, which holds `ways/`, `index.md` and `bin/`)")
    pointer = textwrap.fill(
        f"This skill only points. The ways for this area are held in one doc, `{doc.path}` at the root of the ways "
        f"repository, {place}. Below, each way with its "
        f"moment and its question: read the one the work meets there, by its heading, or the doc whole, and follow "
        f"its links where they bear on the work.", 120)
    listing = "\n".join(
        wrap_item(f"**{w.name}**. When: {phrase(w.text('When') or '')}. Question: {w.text('Settles') or ''}")
        for w in doc.ways)
    body = f"---\nname: {name}\ndescription: >-\n{folded}\n---\n\n# {doc.title}\n\n{pointer}\n\n{listing}\n"
    base = Path(root) / ("skills" if harness is None else f"harnesses/{harness}/skills")
    return base / name / "SKILL.md", body


# ---------------------------------------------------------------- the index


def way_line(way, whole):
    """One way as a wrapped bullet: its moment, its question, what holds it, its doc and heading."""
    held = phrase(way.text("Held by") or "")
    return wrap_item(f"{phrase(way.text('When') or '')}: **{way.text('Settles') or ''}** Held by: {held}. "
                     f"({way_ref(way)})")


def index(whole):
    lines = ["# The index of the ways", "",
             textwrap.fill("Every way, grouped by doc, then by question: its moment, its question, "
                           "what holds it (its rung), and its doc and heading. Built from the docs by "
                           "`tools/plugin/build_plugin.py`; never edit this file by hand.", 120), ""]
    for doc in whole.docs:
        lines += [f"## {doc.title or doc.path} (`{doc.path}`)", ""]
        for way in sorted(doc.ways, key=lambda w: (w.text("Settles") or "").casefold()):
            lines.append(way_line(way, whole))
        lines.append("")
    lines += ["## What each principle settles", ""]
    for principle in whole.principles():
        lines.append(wrap_item(f"**{principle.name}**: {principle.text('Settles')}"))
        for way in whole.serving(principle):
            lines.append(wrap_item(f"{way.text('Settles')} ({way_ref(way)})", indent="  - ", under="    "))
    lines += ["", "## Ways that serve no principle", ""]
    lines += [wrap_item(f"**{w.name}**: {w.text('Settles')} ({way_ref(w)})") for w in whole.serving_none()] or ["None."]
    lines += ["", "## Smaller ways under each larger one", ""]
    found = False
    for larger in whole.ways:
        smaller = whole.within(larger)
        if not smaller:
            continue
        found = True
        lines.append(wrap_item(f"**{larger.name}** ({way_ref(larger)})"))
        lines += [wrap_item(f"{w.name}: {w.text('Settles')} ({way_ref(w)})", indent="  - ", under="    ")
                  for w in smaller]
    if not found:
        lines.append("None.")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- the core


def answer_only(whole, rel, heading):
    doc = whole.by_path.get(rel)
    way = doc.way(heading) if doc else None
    if way is None:
        fail(f"{rel}: no way '{heading}', which tools/plugin/build_plugin.py's CORE names")
    answer = way.get("Answer")
    if answer is None:
        fail(f"{rel}: the way '{heading}' has no *Answer:*")
    return "\n".join(answer.dedented()).strip()


def moment_index(whole):
    """When to read each doc: its path, its skill and its *Read when:* line cut short, one item each."""
    lines = ["## When to read which doc", "",
             textwrap.fill("At each moment below, read the doc named before acting. Where the harness has skills, "
                           "`ways:<name>` loads the same doc. `index.md`, at the folder's root, lists every way by "
                           "moment and question.", 120), ""]
    for doc in whole.docs:
        when = ways_index.opening_read_when(doc)
        if not when:
            fail(f"{doc.path}: its opening needs a '*Read when:*' line, for the core's index")
        lines.append(wrap_item(f"`{doc.path}` (`ways:{Path(doc.path).stem}`): {cut_words(when, INDEX_WORDS)}"))
    return "\n".join(lines) + "\n"


def core(root, whole):
    principles = whole.by_path.get("principles.md")
    frame = ways_index.opening_frame(principles) if principles else None
    if not frame:
        fail("principles.md: its opening needs a paragraph starting '**The frame.**', for the core")
    parts = [CORE_HEAD, textwrap.fill(f"The frame these ways serve: {frame}", 120) + "\n"]
    for rel, heading in CORE:
        parts.append(f"## {heading} ({rel})\n\n{answer_only(whole, rel, heading)}\n")
    parts.append(moment_index(whole))
    return Path(root) / "hooks" / "core.md", "\n".join(parts)


# ---------------------------------------------------------------- the agent


def listed(whole, spec, name):
    """The items of the list that a way's answer opens with the item starting `opener`, as (rel, heading, items)."""
    rel, heading, opener = spec
    doc = whole.by_path.get(rel)
    way = doc.way(heading) if doc else None
    if way is None or way.get("Answer") is None:
        fail(f"{rel}: no way '{heading}' with an *Answer:*, which tools/plugin/build_plugin.py's {name} names")
    lines = way.get("Answer").dedented()
    start = next((i for i, line in enumerate(lines)
                  if re.sub(r"^(?:- |\d+\. )", "", line).lstrip("*").startswith(opener)), None)
    if start is None:
        fail(f"{rel}: no item starting '{opener}' in the answer of '{heading}'")
    items = []
    for line in lines[start + 1:]:
        if not line.strip() or not line.startswith(" "):
            break  # the next item of the answer, or its end
        if line.strip().startswith("- "):
            items.append(line.strip()[2:])
        elif items:
            items[-1] += " " + line.strip()
        # else: the opening item's own continuation lines
    if not items:
        fail(f"{rel}: the item starting '{opener}' holds no list")
    return rel, heading, items


def lens_list(whole):
    rel, heading, items = listed(whole, LENSES, "LENSES")
    if not any(EXTRA_LENS_KEY in item for item in items):
        items.append(EXTRA_LENS)
    return rel, heading, items


def to_agents(items, clone=False):
    """The list's links are relative to ways/; an agent's file is in agents/, so a bare doc name gains ../ways/. In a
    harness's package the agent may be moved, so it gains ways/, the doc's place in the ways' clone."""
    prefix = "ways/" if clone else "../ways/"
    return [re.sub(r"\]\(([a-z-]+\.md)\)", rf"]({prefix}\1)", item) for item in items]


DESCRIPTIONS = {
    "fresh-check": ("A fresh check of a design before it goes to the person: reads it cold against the record and the",
                    "lenses that recur. Give it the design's path, the project's STATE and the project's own lenses."),
    "piece": ("An agent for one piece of work a session hands off: it brings the ways' common rules for a piece, so",
              "its brief holds only the piece's own part. Give it the brief's path, its worktree and its branch."),
}
DOCS_PLACE = {False: "in the `ways` folder of the plugin, one folder up from this file's",
              True: "in the `ways` folder of the ways' clone"}


def fresh_check_body(whole, clone=False):
    rel, heading, items = lens_list(whole)
    lenses = "\n".join(wrap_item(item) for item in to_agents(items, clone))
    intro = textwrap.fill(
        "You are a fresh check: you read a design cold, before it goes to the person, and report what you find. You "
        "change no file, run no git write and send no message. The session that calls you gives you the design's "
        "path, the project's record (its STATE: the person's aims and decisions) and the project's own lenses; read "
        "them all, and the docs the design would change. The ways' docs named below are "
        f"{DOCS_PLACE[clone]}.", 120)
    ask = textwrap.fill(
        "Read the design against the record: does it carry out what the person decided, no more and no less? Then "
        "read it against each lens below, and the project's own. Report each finding by weight, with its section and "
        "line, what is wrong and what would fix it. Say plainly when a lens found nothing. Return your findings as "
        "text.", 120)
    return (f"{intro}\n\n{ask}\n\n## The lenses that recur\n\n{lenses}\n\n"
            + textwrap.fill(f"Built from `{rel}`, *{heading}*, by `tools/plugin/build_plugin.py`; never edit this "
                            "file by hand.", 120) + "\n")


def piece_body(whole, clone=False):
    rel, heading, items = listed(whole, PIECE, "PIECE")
    rules = "\n".join(wrap_item(item) for item in to_agents(items, clone))
    intro = textwrap.fill(
        "You are an agent for one piece of work, handed off by a session. Your brief, which the session gives you as a "
        "file's path or as text, holds the piece's own part: where the work stands, where you work, what to build, its "
        "checks, and what your report must say. Read it whole first, the docs it names, and the project's page of how "
        "a session works where it has one (its own ways, and what it grants a piece). The common rules below hold "
        f"for every piece; keep them as written. The ways' docs they name are {DOCS_PLACE[clone]}: read one where a "
        "rule needs it. Where the brief and a rule below conflict, stop short of the conflict and say so in your "
        "report.", 120)
    return (f"{intro}\n\n## The common rules\n\n{rules}\n\n"
            + textwrap.fill(f"Built from `{rel}`, *{heading}*, by `tools/plugin/build_plugin.py`; never edit this "
                            "file by hand.", 120) + "\n")


BODIES = {"fresh-check": fresh_check_body, "piece": piece_body}
CLAUDE_EXTRA = {"fresh-check": "tools: Read, Grep, Glob, Bash, WebFetch\nmodel: sonnet", "piece": "model: sonnet"}
TOML_LITERAL = "'" * 3


def agent_file(harness, name, body):
    """An agent's file for a harness (None is Claude Code's), as (name of the file, text)."""
    desc = "\n".join("  " + line for line in DESCRIPTIONS[name])
    if harness == "codex":
        flat = " ".join(DESCRIPTIONS[name]).replace("\\", "\\\\").replace('"', '\\"')
        if TOML_LITERAL in body:
            fail(f"agent {name}: its text holds {TOML_LITERAL}, which Codex's TOML literal string cannot")
        return f"{name}.toml", (f'name = "{name}"\ndescription = "{flat}"\n'
                                f"developer_instructions = {TOML_LITERAL}\n{body}{TOML_LITERAL}\n")
    # Claude Code gets its tools and model; opencode takes its name from the file, and a mode; Grok Build's fresh-check
    # is read-only; Gemini CLI and Antigravity (whose format is unconfirmed) take a name and a description.
    readonly = "\nreadonly: true" if name == "fresh-check" else ""
    head = {None: f"name: {name}\ndescription: >-\n{desc}\n{CLAUDE_EXTRA[name]}",
            "opencode": f"description: >-\n{desc}\nmode: subagent",
            "grok-build": f"name: {name}\ndescription: >-\n{desc}{readonly}"
            }.get(harness, f"name: {name}\ndescription: >-\n{desc}")
    return f"{name}.md", f"---\n{head}\n---\n\n{body}"


def agents(root, whole, harness=None):
    base = Path(root) / ("agents" if harness is None else f"harnesses/{harness}/agents")
    files = []
    for name, make in BODIES.items():
        filename, text = agent_file(harness, name, make(whole, clone=harness is not None))
        files.append((base / filename, text))
    return files


# ---------------------------------------------------------------- the harnesses' packages

# The harnesses besides Claude Code, each built to harnesses/<name>/ (design section 5): its manifest's place, the
# variable of its own that names the package's folder, whether it has an AGENTS.md with the core inlined (where there
# is no import: a build output, never edited by hand; opencode's too, beside its plugin), and its hook events (its own names) with what each prints. The
# hooks call bin/ways-hook, two folders up from the package in the clone. Antigravity, Grok Build and Codex are said to
# honour Claude Code's name for the folder (CLAUDE_PLUGIN_ROOT): unconfirmed (report D).
HARNESS_PLUGINS = {
    "gemini-cli": {"manifest": "gemini-extension.json", "root": "${extensionPath}", "inlined": False,
                   "events": (("SessionStart", "session-start"), ("BeforeAgent", "prompt"))},
    "antigravity": {"manifest": "plugin.json", "root": "${CLAUDE_PLUGIN_ROOT}", "inlined": True,
                    "events": (("PreInvocation", "prompt"),)},
    "grok-build": {"manifest": ".cursor-plugin/plugin.json", "root": "${CLAUDE_PLUGIN_ROOT}", "inlined": True,
                   "events": (("sessionStart", "session-start"),)},
    "codex": {"manifest": ".codex-plugin/plugin.json", "root": "${CLAUDE_PLUGIN_ROOT}", "inlined": True,
              "events": (("SessionStart", "session-start"), ("UserPromptSubmit", "prompt"))},
}
OPENCODE = "opencode"
HARNESS_FOLDERS = [*HARNESS_PLUGINS, OPENCODE]
MANIFEST_DESCRIPTION = "The ways of working: a few always on, and a skill per area pointing to its doc."

OPENCODE_PLUGIN = """// Built by tools/plugin/build_plugin.py; never edit this file by hand.
// Puts the time in the system prompt before each model call, from bin/ways-hook three folders up from this file in
// the ways' clone. The hook's name is unconfirmed on opencode 1.19.6 (report D).
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const hook = fileURLToPath(new URL("../../../bin/ways-hook", import.meta.url));

function theTime() {
  const args = ["run", "--no-project", "python", "-X", "utf8", "-I", hook, "opencode", "prompt"];
  return execFileSync("uv", args, { encoding: "utf8" });
}

export const Ways = async () => ({
  "experimental.chat.system.transform": async (_input, output) => {
    output.system.push(theTime());
  },
});
"""


def hook_command(base, harness, event):
    return f'uv run --no-project python -X utf8 -I "{base}/bin/ways-hook" {harness} {event}'


def hooks_config(harness):
    """A hooks config calling bin/ways-hook: for Claude Code (None) or one of HARNESS_PLUGINS."""
    if harness is None:
        base, events = "${CLAUDE_PLUGIN_ROOT}", (("SessionStart", "session-start"), ("UserPromptSubmit", "prompt"))
        name = "claude-code"
    else:
        spec = HARNESS_PLUGINS[harness]
        base, events, name = spec["root"] + "/../..", spec["events"], harness
    commands = {event: hook_command(base, name, kind) for event, kind in events}
    if harness is None:
        # Claude Code runs the command line through a shell, so where `uv` is not on its path the start hook still
        # prints the core and the folder line, as `cat` and `printf` did before the script (narrowest reading: only
        # the start hook, whose text is whole without the script).
        commands["SessionStart"] += (f' || {{ cat "{base}/hooks/core.md"; printf \'\\nThe ways folder: %s (its docs in '
                                     f'ways/, its commands in bin/)\\n\' "{base}"; }}')
    if harness == "grok-build":
        return json.dumps({"version": 1, "hooks": {e: [{"command": c}] for e, c in commands.items()}}, indent=2) + "\n"
    return json.dumps({"hooks": {e: [{"hooks": [{"type": "command", "command": c}]}] for e, c in commands.items()}},
                      indent=2) + "\n"


def plugin_version(root):
    path = Path(root) / ".claude-plugin" / "plugin.json"
    if not path.is_file():
        fail(f"{path}: the plugin's manifest, whose version the harnesses' manifests take, is not there")
    return json.loads(path.read_text(encoding="utf-8"))["version"]


ITEM_START = re.compile(r"^( *)(?:[-*+]|\d{1,9}[.)]) +")


def rewrap_long(text):
    """Refill each paragraph or list item that has a line over 120 characters, keeping its first line's marker and
    its continuation indent; a longer link can push a line over."""
    out, item = [], []

    def flush():
        if any(len(line) > 120 for line in item):
            marker = ITEM_START.match(item[0])
            first = item[0][:marker.end()] if marker else re.match(r" *", item[0]).group()
            rest = item[1][:len(item[1]) - len(item[1].lstrip())] if len(item) > 1 else " " * len(first)
            body = " ".join(line.strip() for line in item)[len(first.strip()):].strip() if marker else " ".join(
                line.strip() for line in item)
            out.append(textwrap.fill(body, 120, initial_indent=first, subsequent_indent=rest, break_on_hyphens=False,
                                     break_long_words=False))
        else:
            out.extend(item)
        item.clear()

    for line in text.split("\n"):
        if not line.strip() or ITEM_START.match(line) or line.startswith("#"):
            flush()
        if not line.strip() or line.startswith("#"):
            out.append(line)
        else:
            item.append(line)
    flush()
    return "\n".join(out)


def agents_md(core_text):
    """The core inlined; its links are relative to ways/, so each gains the two folders up from the package."""
    core_text = re.sub(r"\]\(([a-z-]+\.md)\)",
                       lambda m: "](../../" + ("" if m.group(1) == "principles.md" else "ways/") + m.group(1) + ")",
                       core_text)
    core_text = rewrap_long(core_text)
    return (core_text.rstrip("\n") + "\n\nThe ways folder is the ways' clone: the folder that holds `ways/`, `index.md` "
            "and `bin/`.\n")


def harness_outputs(root, whole, core_text):
    """Claude Code's hooks config, and each other harness's package, as (path, text)."""
    out = [(Path(root) / "hooks" / "hooks.json", hooks_config(None))]
    version = plugin_version(root)
    for harness, spec in HARNESS_PLUGINS.items():
        base = Path(root) / "harnesses" / harness
        manifest = json.dumps({"name": "ways", "version": version, "description": MANIFEST_DESCRIPTION}, indent=2)
        out.append((base / spec["manifest"], manifest + "\n"))
        out.append((base / "hooks" / "hooks.json", hooks_config(harness)))
        if spec["inlined"]:
            out.append((base / "AGENTS.md", agents_md(core_text)))
    # opencode has no import, only an `instructions` key that takes a file's path, so it too gets the core inlined.
    out.append((Path(root) / "harnesses" / OPENCODE / "plugins" / "ways.js", OPENCODE_PLUGIN))
    out.append((Path(root) / "harnesses" / OPENCODE / "AGENTS.md", agents_md(core_text)))
    for harness in HARNESS_FOLDERS:
        out += [skill(root, d, harness) for d in whole.docs] + agents(root, whole, harness)
    return out


# ---------------------------------------------------------------- the whole


def outputs(root):
    """Every built file of a product folder, as (path, text). Refuses (exits) where a doc cannot be built from."""
    docs, whole = load(root)
    core_path, core_text = core(root, whole)
    return ([skill(root, d) for d in docs] + [(Path(root) / "index.md", index(whole)), (core_path, core_text)]
            + agents(root, whole) + harness_outputs(root, whole, core_text))


def stale_files(root, write=False):
    """The built files that are out of date, as paths in the product; with write, write them first."""
    root = Path(root)
    built = outputs(root)
    stale = []
    for path, body in built:
        current = path.read_bytes().decode("utf-8") if path.exists() else None
        if current == body:
            continue
        stale.append(path.relative_to(root).as_posix())
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body.encode("utf-8"))
    names = {p.parts[-2] for p, _ in built if p.parts[-1] == "SKILL.md"}
    for skills in [root / "skills"] + [root / "harnesses" / h / "skills" for h in HARNESS_FOLDERS]:
        if skills.is_dir():
            stale += [f"{skills.relative_to(root).as_posix()}/{d.name} (no doc)" for d in sorted(skills.iterdir())
                      if d.is_dir() and d.name not in names]
    return stale


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args not in ([], ["--check"]):
        sys.exit(__doc__)
    check = args == ["--check"]
    stale = stale_files(ROOT, write=not check)
    count = len(outputs(ROOT))
    if check and stale:
        print("out of date: " + ", ".join(stale))
        sys.exit(1)
    print(("checked" if check else "built") + f": {count} files" + (f", {len(stale)} changed" if stale else ""))


if __name__ == "__main__":
    main()
