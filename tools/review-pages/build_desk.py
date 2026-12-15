"""Build the review desk from a project's STATE.md, its one holder (never edit the desk by hand).

Usage, from the ways clone:
  uv run --project <ways clone> python -X utf8 -I tools/review-pages/build_desk.py
      <STATE.md> <out index.html> <head.html> "<by>"

After the desk is written, the state check (tools/state-check) is run on the same STATE and its findings are printed;
they never change the exit code.

STATE is read by the section numbers of ways/the-record.md (2 decisions, 4 waiting, 5 next). Section 4 gives the
desk's bands: each "### " group a band, each "#### " item a heading (linked to its "Page:" line) with its text.
Section 2's entry leads give "Decided lately", section 5's Costs paragraph (week.py's) "Costs", and its trials table
"Trials under way". The desk is named from STATE's own title: the words before its first colon, then "review desk".

The page's head gets a `claude:search` meta right after its <title>: what the desk is, and what waits on the person.
"""
import html
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build2 import body_html, head_with, inline, plain, search_description, stamp, state_section  # noqa: E402

STATE, OUT, HEAD, BY = sys.argv[1:5]
STAMP = stamp(BY)  # the time read from the clock here (build2.stamp)

md = io.open(STATE, encoding="utf-8").read()
_h1 = re.search(r"^# (.+)$", md, flags=re.M)
if not _h1:
    sys.exit(f"{STATE} has no title line (`# ...`) to name the desk from")
TITLE = _h1.group(1).split(":")[0].strip() + " review desk"
STATE_NAME = html.escape(os.path.basename(STATE))


def items(sec4):
    """[(group, [(title, text, page)])] from section 4."""
    groups = []
    for g in re.split(r"^### ", sec4, flags=re.M)[1:]:
        gtitle, _, rest = g.partition("\n")
        its = []
        for it in re.split(r"^#### ", rest, flags=re.M)[1:]:
            ititle, _, body = it.partition("\n")
            page = re.search(r"^- Page: (\S+)", body, flags=re.M)
            body = re.sub(r"^- Page: \S+\n?", "", body, flags=re.M).strip()
            its.append((ititle.strip(), body, page.group(1) if page else None))
        groups.append((gtitle.strip(), its))
    return groups


def for_him(t):
    """The desk speaks to the person in its own headings; the items keep STATE's words."""
    return t.replace("Needs his word", "Needs your word").replace("Coming to him", "Coming to you")


groups = items(state_section(md, 4))
needs = [t for g, its in groups if g.startswith("Needs his word") for t, _, _ in its]
ask = ("<b>Needs your word:</b> " + inline("; ".join(needs)) + ".") if needs else "Nothing waits on your word."

leads = re.findall(r"^- \*\*(20[0-9]{2}-[0-9]{2}-[0-9]{2}, [^*]+?):?\*\*", state_section(md, 2), flags=re.M)
trials = re.search(r"^\| Trial \|.*?(?=\n\n|\Z)", state_section(md, 5), flags=re.M | re.S)
costs = re.search(r"^\*\*Costs \(.*?(?=\n\n|\Z)", state_section(md, 5), flags=re.M | re.S)

# What the desk is, for its claude:search meta: its own title, what it lists, and what waits on the person.
opening = ("It lists what waits on the person, what was decided lately, the costs and the trials under way, all built "
           "from the project's STATE. " + plain(re.sub(r"<[^>]+>", "", ask)))
head = head_with(io.open(HEAD, encoding="utf-8").read(), html.escape(TITLE, quote=False),
                 search_description(TITLE, opening))
# An item with a page gets a button to open it, as well as its linked heading, so the way to review it is plain.
head = head.replace("</head>", "<style>.open{display:inline-block;margin:4px 0 8px;padding:8px 16px;border-radius:8px;"
                    "background:var(--acc);color:var(--bg);font-weight:600;text-decoration:none}"
                    ".open:hover{filter:brightness(1.1)}</style></head>", 1)
page = [head, '<body><header class="band strip"><div class="wrap">', f"<h1>{html.escape(TITLE, quote=False)}</h1>",
        f'<p class="ask">{ask}</p>',
        f'<p class="meta">{STAMP} · built from <code>{STATE_NAME}</code> sections 2, 4 and 5, its one holder</p>'
        "</div></header>"]
if costs:
    page.append('<section class="band"><div class="wrap"><h2>Costs</h2>' + body_html(costs.group(0))
                + "</div></section>")
for i, (g, its) in enumerate(groups):
    inner = "".join(
        (f'<h3><a href="{html.escape(p)}">{inline(t)}</a></h3>' if p else f"<h3>{inline(t)}</h3>") + body_html(b)
        + (f'<p><a class="open" href="{html.escape(p)}">Open the page to review</a></p>' if p else "")
        for t, b, p in its)
    cls = "plate" if i % 2 == 0 else ""
    page.append(f'<section class="band {cls}"><div class="wrap"><h2>{inline(for_him(g))}</h2>' + inner
                + "</div></section>")
if leads:
    page.append('<section class="band"><div class="wrap"><h2>Decided lately</h2>'
                + body_html("\n".join("- " + l for l in leads))
                + f'<p class="src">Each in your words, dated, in <code>{STATE_NAME}</code> section 2.</p>'
                "</div></section>")
if trials:
    page.append('<section class="band plate"><div class="wrap"><h2>Trials under way</h2>'
                + body_html(trials.group(0)) + "</div></section>")
page.append("</body></html>\n")
io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(page))
print("written", OUT, "|", len(needs), "needing his word,", sum(len(i) for _, i in groups), "items,", len(leads),
      "decisions")

# The state check's findings on the STATE just read, printed after the desk is written. They never change the exit code.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "state-check"))
try:
    import state_check  # noqa: E402
    _found = state_check.check(STATE)
except Exception as _error:  # the desk is built; a failed check is said, not raised
    print(f"state check not run: {_error}")
else:
    for _line, _kind, _detail in _found:
        print(f"{STATE}:{_line}: {_kind}: {_detail}")
    print(f"state-check: {len(_found)} finding{'' if len(_found) == 1 else 's'}")
