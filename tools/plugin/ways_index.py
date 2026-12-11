"""The parser of the ways: reads the docs of ways/ and principles.md into ways, their fields and their links.

A way is a `## ` heading other than `## Retired`; its fields are the top-level bullets `- *When:*` and the rest, in the
order FIELDS gives (the design's section 1). The text before a doc's first `## ` is its opening. The `## Retired`
section holds the retired ways, each a bullet. Fenced code blocks are never read for headings or fields.

This module only reads: it refuses nothing. check_ways.py holds the rules, and build_plugin.py builds from what is
read here. Standard library only.

Narrowest readings, where the design is silent:
- A field's text runs from its bullet to the next top-level field bullet, the next `## ` heading or the end of the
  file. A line that is not indented, not blank and not a field, after the first field, is kept as `stray` (the check
  refuses it), never added to a field.
- A retired way is a top-level bullet that opens with its name in bold or italics, holds `Retired YYYY-MM-DD` and
  names its successor after `Replaced by` in the form of a link (see parse_link).
- A project's page (parse_doc with page=True) keeps parts of its own (a table of facts, a part on its old systems):
  there a `## `, `### ` or `#### ` heading is a way only if its first line that is not blank is a field bullet; any
  other heading opens a part, whose lines are not read as ways. `## Retired` holds the page's retired ways.
"""

import posixpath
import re
from dataclasses import dataclass, field
from pathlib import Path

# The fields of a way, in the order they must stand, and which may be left out.
FIELDS = ("When", "Settles", "Answer", "Why", "Serves", "Within", "See also", "Since", "Held by")
OPTIONAL = ("Within", "See also")

FIELD_RE = re.compile(r"^- \*(" + "|".join(re.escape(f) for f in FIELDS) + r"):\*[ \t]*(.*)$")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
LINK_RE = re.compile(
    r"^\s*(?P<kind>narrows|adds to|cites)?\s*(?:(?:\[[^\]]*\]\((?P<href>[^)\s]*)\)|`(?P<code>[^`\s]+\.md)`)\s*,?\s*)?"
    r"\*(?P<heading>[^*]+)\*"
)
RETIRED_RE = re.compile(r"^- (?:\*\*(?P<bold>[^*]+)\*\*|\*(?P<ital>[^*]+)\*)")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass
class Field:
    name: str
    line: int  # the line of the bullet, counted from 1
    lines: list  # the text after the marker on the first line, then the following lines as written

    @property
    def text(self):
        """The field on one line: its parts stripped and joined with single spaces."""
        return " ".join(" ".join(self.lines).split())

    def dedented(self):
        """The lines as they stand under the bullet: the first one's text, then the rest without two spaces."""
        out = [self.lines[0]] if self.lines[0].strip() else []
        for line in self.lines[1:]:
            out.append(line[2:] if line.startswith("  ") else line.lstrip())
        while out and not out[-1].strip():
            out.pop()
        return out


@dataclass
class Way:
    name: str
    doc: str  # the doc's path in the product ("ways/writing.md", "principles.md")
    line: int
    fields: list = field(default_factory=list)  # Field, in the order written (a field may appear twice)
    stray: list = field(default_factory=list)  # (line, text) outside any field

    def get(self, name):
        """The first field of that name, or None."""
        return next((f for f in self.fields if f.name == name), None)

    def text(self, name):
        found = self.get(name)
        return found.text if found else None


@dataclass
class Retired:
    name: str
    doc: str
    line: int
    date: str  # "" where the bullet holds none
    successor: str  # the text after "Replaced by", "" where the bullet names none


@dataclass
class Doc:
    path: str
    title: str
    opening: list  # the lines before the first `## `
    ways: list
    retired: list
    retired_line: int = 0  # the line of `## Retired`, 0 where there is none

    def way(self, name):
        return next((w for w in self.ways if w.name == name), None)


@dataclass
class Link:
    kind: str  # "narrows", "adds to", "cites" or ""
    href: str  # "" where the link names no doc (the heading is in the doc that holds it)
    heading: str


def parse_link(text):
    """Read `[doc](href), *Heading*`, or the doc in backticks as a project's page cites it (a leading `narrows`,
    `adds to` or `cites` allowed, the link left out for a heading in the same doc). Returns a Link, or None where no
    heading stands first."""
    found = LINK_RE.match(text)
    if not found:
        return None
    href = (found.group("href") or found.group("code") or "").split("#")[0]
    return Link(found.group("kind") or "", href, found.group("heading").strip())


def fence_state(line, state):
    """Track fenced code blocks: returns (new state, whether the line is code), as the prose check does."""
    found = FENCE_RE.match(line)
    if state is None:
        return ((found.group(1)[0], len(found.group(1))), True) if found else (None, False)
    if found and found.group(1)[0] == state[0] and len(found.group(1)) >= state[1] and not found.group(2).strip():
        return None, True
    return state, True


def parse_retired(lines, first, path):
    """The retired bullets of a `## Retired` section whose first body line is number `first`."""
    entries = []
    current = None
    state = None
    for number, line in enumerate(lines, start=first):
        state, in_code = fence_state(line, state)
        if not in_code and line.startswith("- "):
            current = [number, [line]]
            entries.append(current)
        elif current is not None and (line.startswith(" ") or not line.strip()):
            current[1].append(line)
    retired = []
    for number, bullet in entries:
        text = " ".join(" ".join(bullet).split())
        named = RETIRED_RE.match(bullet[0])
        name = (named.group("bold") or named.group("ital")).strip() if named else ""
        dated = re.search(r"\bRetired (\d{4}-\d{2}-\d{2})", text)
        replaced = re.search(r"\bReplaced by (.*)$", text)
        retired.append(Retired(name, path, number, dated.group(1) if dated else "",
                               replaced.group(1) if replaced else ""))
    return retired


def opens_a_way(lines, number):
    """On a project's page: whether the heading at line number (counted from 1) is opened by a field bullet."""
    following = next((line for line in lines[number:] if line.strip()), "")
    return FIELD_RE.match(following) is not None


def parse_doc(path, text, page=False):
    """Read one doc. path is its path in the product (or a project's page name); text is its content. page: read it
    as a project's page, whose headings are ways only where a field opens them."""
    lines = text.replace("\r\n", "\n").split("\n")
    title = ""
    opening, ways, retired, parts = [], [], [], []
    retired_line = 0
    current = None  # the way being read
    in_retired = False
    retired_lines, retired_first = [], 0
    state = None
    field_now = None
    for number, line in enumerate(lines, start=1):
        state, in_code = fence_state(line, state)
        level = len(line) - len(line.lstrip("#"))
        is_heading = not in_code and (level == 2 or page and level in (3, 4)) and line[level:level + 1] == " "
        if is_heading:
            if in_retired:
                retired.extend(parse_retired(retired_lines, retired_first, path))
            heading = line[level:].strip()
            in_retired = level == 2 and heading == "Retired"
            if in_retired:
                retired_line, retired_lines, retired_first = number, [], number + 1
                current = None
            elif page and not opens_a_way(lines, number):
                current = None  # a part of the page
                parts.append(heading)
            else:
                current = Way(heading, path, number)
                ways.append(current)
            field_now = None
            continue
        if in_retired:
            retired_lines.append(line)
            continue
        if current is None:
            if parts:
                continue  # a part's own text
            opening.append(line)
            if not title and line.startswith("# "):
                title = line[2:].strip()
            continue
        marker = None if in_code and field_now is not None else FIELD_RE.match(line)
        if marker:
            field_now = Field(marker.group(1), number, [marker.group(2)])
            current.fields.append(field_now)
        elif field_now is not None and (in_code or line.startswith(" ") or not line.strip()):
            field_now.lines.append(line)
        elif line.strip():
            current.stray.append((number, line.strip()))
            field_now = None
    if in_retired:
        retired.extend(parse_retired(retired_lines, retired_first, path))
    for way in ways:
        for item in way.fields:
            while len(item.lines) > 1 and not item.lines[-1].strip():
                item.lines.pop()
    return Doc(path, title, opening, ways, retired, retired_line)


def load(root):
    """Every doc of a product folder: the docs of ways/ in name order, then principles.md."""
    root = Path(root)
    paths = sorted((root / "ways").glob("*.md")) + [root / "principles.md"]
    return [parse_doc(p.relative_to(root).as_posix(), p.read_bytes().decode("utf-8")) for p in paths if p.exists()]


def serves_frame(way):
    """Whether the way's *Serves:* names the frame: `the frame, *<clause>*`, which only a principle holds."""
    return (way.text("Serves") or "").lower().startswith("the frame")


def find_target(by_path, doc, link, project=frozenset()):
    """The way a link written in `doc` names: a Way, or a string saying why there is none. by_path maps each doc's
    path to the doc. A link in a project's page (its path in `project`) is read from the product's root, a link in a
    product doc from that doc's folder."""
    base = "" if doc.path in project else posixpath.dirname(doc.path)
    path = posixpath.normpath(posixpath.join(base, link.href)) if link.href else doc.path
    found = by_path.get(path)
    if found is None:
        return f"no doc {link.href or path}"
    way = found.way(link.heading)
    if way is None:
        return f"no way *{link.heading}* in {path}"
    return way


def opening_read_when(doc):
    """The doc's `*Read when:*` line in its opening, joined, or None."""
    text = "\n".join(doc.opening)
    found = re.search(r"^\*Read when:\* (.+?)(?:\n\n|\Z)", text, flags=re.M | re.S)
    return " ".join(found.group(1).split()) if found else None


def opening_frame(doc):
    """The first sentence of the paragraph that opens `**The frame.**`, or None."""
    text = "\n".join(doc.opening)
    found = re.search(r"\*\*The frame\.\*\* (.+?)(?:\n\n|\Z)", text, flags=re.S)
    if not found:
        return None
    paragraph = " ".join(found.group(1).split())
    return paragraph.split(". ")[0].rstrip(".") + "."
