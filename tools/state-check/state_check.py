"""The state check: reports where a project's STATE.md has left the shape of ways/the-record.md, *A project's STATE*.

Usage: state_check.py <STATE.md>

Reports, one line each, `file:line: kind: detail`:
  opening          the lines before the `## 1.` heading are over OPENING_MAX
  section-length   section 2 or section 5 is over its limit and links no history file
  no-source        a `#### ` item in section 4 has no `- Source:` line
  source-no-file   its Source line names no file
  source-not-found a file it names is not in the STATE file's folder or its parent
  no-proposal      a file it names has no entry in the project's proposals set

Exit code: 0 when nothing is found, 1 when anything is found, 2 on a usage error or an unreadable file.
Standard library only. It never writes.

The three limits are written in ways/the-record.md ("Its lengths"), which stays their one holder; a test reads that
line and fails if these numbers differ from it.
"""

import argparse
import os
import re
import sys

OPENING_MAX = 20
SECTION_MAX = {2: 400, 5: 120}

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
SECTION_HEADING = re.compile(r"^## (\d+)\.")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)[^)]*\)")
TICKS = re.compile(r"`([^`]+)`")
BARE_FILE = re.compile(r"[\w./\\-]+\.[A-Za-z0-9]{1,6}\b")


def outside_code(lines):
    """Yield (line number from 1, text) for each line that is not inside a fenced code block."""
    fence = None
    for number, line in enumerate(lines, 1):
        found = FENCE.match(line)
        if fence is None:
            if found:
                fence = found.group(1)[0]
                continue
            yield number, line
        elif found and found.group(1)[0] == fence:
            fence = None


def split_sections(lines):
    """(opening end line, {section number: (first line, last line)}), lines counted from 1.

    A section runs from its `## N.` heading to the line before the next `## ` heading, trailing blank lines left out.
    The opening is every line before the first numbered heading.
    """
    headings = [(number, line) for number, line in outside_code(lines) if line.startswith("## ")]
    sections = {}
    first = None
    for index, (number, line) in enumerate(headings):
        found = SECTION_HEADING.match(line)
        if not found:
            continue
        if first is None:
            first = number
        end = headings[index + 1][0] - 1 if index + 1 < len(headings) else len(lines)
        while end > number and not lines[end - 1].strip():
            end -= 1
        sections.setdefault(int(found.group(1)), (number, end))
    opening_end = (first - 1) if first else len(lines)
    while opening_end > 0 and not lines[opening_end - 1].strip():
        opening_end -= 1
    return opening_end, sections


def has_history_link(lines):
    return any("history" in target.lower() for line in lines for target in LINK.findall(line))


def source_files(text):
    """The file names a Source line gives: link targets, then backticked spans, else bare names. URLs are left out."""
    found = [t for t in LINK.findall(text)] + TICKS.findall(text)
    if not found:
        found = BARE_FILE.findall(text)
    names = []
    for item in found:
        item = item.split("#")[0].strip()
        if not item or re.match(r"[A-Za-z][A-Za-z0-9+.-]*://", item) or item.startswith("mailto:"):
            continue
        if not ("/" in item or "\\" in item or re.search(r"\.[A-Za-z0-9]{1,6}$", item)):
            continue
        if item not in names:
            names.append(item)
    return names


def resolve(name, folders):
    for folder in folders:
        path = os.path.normpath(os.path.join(folder, name))
        if os.path.isfile(path):
            return path
    return None


def has_entry(path, folders):
    """Whether the source file has an entry in the project's proposals set.

    A `proposals.md` beside STATE (or in its parent) must mention the file's name; or the file is in a `proposals/`
    folder beside STATE (or in its parent), where its existing is its entry.
    """
    name = os.path.basename(path)
    for folder in folders:
        beside = os.path.normpath(os.path.join(folder, "proposals"))
        if os.path.normcase(os.path.dirname(path)) == os.path.normcase(beside):
            return True
        listing = os.path.join(folder, "proposals.md")
        if os.path.isfile(listing):
            with open(listing, encoding="utf-8") as handle:
                if name in handle.read():
                    return True
    return False


def section4_items(lines, span):
    """[(heading line, title, [(line, text) of the item's body])] for each `#### ` item in section 4."""
    first, last = span
    items = []
    for number, line in outside_code(lines[:last]):
        if number <= first:
            continue
        if line.startswith("#### "):
            items.append((number, line[5:].strip(), []))
        elif line.startswith("### ") and items:
            items.append((number, None, []))  # an end mark: the group's heading closes the item before it
        elif items:
            items[-1][2].append((number, line))
    return [item for item in items if item[1] is not None]


def check(path):
    """The findings for the STATE file at path: a list of (line, kind, detail), in line order. Raises OSError."""
    with open(path, "rb") as handle:
        try:
            text = handle.read().decode("utf-8")
        except UnicodeDecodeError as error:
            raise OSError("%s: not UTF-8 (%s)" % (path, error))
    lines = text.split("\n")
    lines = [line.rstrip("\r") for line in lines]
    folder = os.path.dirname(os.path.abspath(path))
    folders = [folder, os.path.dirname(folder)]
    findings = []

    opening_end, sections = split_sections(lines)
    if opening_end > OPENING_MAX:
        findings.append((1, "opening", "%d lines before the first section, over %d" % (opening_end, OPENING_MAX)))

    for number, limit in sorted(SECTION_MAX.items()):
        if number not in sections:
            continue
        first, last = sections[number]
        length = last - first + 1
        if length > limit and not has_history_link(lines[first - 1:last]):
            findings.append((first, "section-length",
                             "section %d is %d lines, over %d, and links no history file" % (number, length, limit)))

    if 4 in sections:
        for number, title, body in section4_items(lines, sections[4]):
            source = [(n, t) for n, t in body if t.startswith("- Source:")]
            if not source:
                findings.append((number, "no-source", "item has no `- Source:` line: %s" % title))
                continue
            at, line = source[0]
            names = source_files(line[len("- Source:"):])
            if not names:
                findings.append((at, "source-no-file", "the Source line names no file: %s" % title))
            for name in names:
                found = resolve(name, folders)
                if not found:
                    findings.append((at, "source-not-found",
                                     "%s is not in %s or its parent" % (name, os.path.basename(folder))))
                elif not has_entry(found, folders):
                    findings.append((at, "no-proposal", "%s has no entry in the proposals set" % name))
    return sorted(findings)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="state_check.py",
        description="Report where a project's STATE.md has left the shape of ways/the-record.md.",
    )
    parser.add_argument("state", metavar="STATE.md")
    args = parser.parse_args(argv)  # exits with 2 on a usage error
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8", newline="\n")
    try:
        findings = check(args.state)
    except OSError as error:
        print("state_check.py: %s" % error, file=sys.stderr)
        return 2
    for line, kind, detail in findings:
        print("%s:%d: %s: %s" % (args.state, line, kind, detail))
    print("state-check: %d finding%s" % (len(findings), "" if len(findings) == 1 else "s"))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
