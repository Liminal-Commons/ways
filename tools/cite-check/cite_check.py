"""The cite check: finds each citation of a way in a project's Markdown files and reports any that does not resolve.

Usage: cite_check.py <file or folder>... [--ways <folder>]

A citation is `ways/<doc>.md` in backticks, then optionally a comma and one or more headings in italics, joined by
*and* or commas, as in:  `ways/the-record.md`, *A project's STATE* and *Retiring a way*.
A heading resolves when that doc has a `## ` heading with exactly that text; a doc cited without a heading resolves
when the doc exists. A paragraph's lines are joined with spaces before matching, so a citation may wrap.
Text inside fenced code blocks is not read. Folders are walked for `*.md`.

Output: `file:line: <doc>, *<heading>*: not found` for each citation that does not resolve (`file:line: <doc>: not
found` for a doc cited alone), then `cite-check: N citations, M not found`. Each heading counts as one citation.
Exit code: 0 when every citation resolves, 1 when any does not, 2 on a usage error or an unreadable path.
Standard library only. It never writes.
"""

import argparse
import os
import re
import sys

SKIP_DIRS = {".git", ".venv", "node_modules"}
DEFAULT_WAYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ways")

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
DOC = re.compile(r"`ways/([A-Za-z0-9_.-]+\.md)`")
HEADING = r"\*([^*\n]+)\*"
# After a doc: a comma, a first heading, then more headings joined by a comma, the word and, or both.
HEADINGS = re.compile(r"\s*,\s*" + HEADING + r"(?:\s*(?:,\s*and\s+|,\s*|\s+and\s+)" + HEADING + r")*")
EACH_HEADING = re.compile(HEADING)


def squash(text):
    return " ".join(text.split())


def paragraphs(lines):
    """Yield each paragraph outside fenced code as a list of (line number from 1, stripped line)."""
    fence = None
    current = []
    for number, line in enumerate(lines, 1):
        found = FENCE.match(line)
        if fence is not None:
            if found and found.group(1)[0] == fence:
                fence = None
            continue
        if found:
            fence = found.group(1)[0]
            if current:
                yield current
                current = []
            continue
        if line.strip():
            current.append((number, line.strip()))
        elif current:
            yield current
            current = []
    if current:
        yield current


def citations(text):
    """[(line, doc, [headings])] in a Markdown file's text; the line is where the doc's name stands."""
    found = []
    for paragraph in paragraphs(text.split("\n")):
        joined = ""
        starts = []
        for number, line in paragraph:
            starts.append((len(joined), number))
            joined += line + " "
        for match in DOC.finditer(joined):
            line = [n for offset, n in starts if offset <= match.start()][-1]
            rest = HEADINGS.match(joined, match.end())
            headings = [squash(h) for h in EACH_HEADING.findall(rest.group(0))] if rest else []
            found.append((line, match.group(1), headings))
    return found


class Ways:
    """The `## ` headings of each doc in the ways folder, read once."""

    def __init__(self, folder):
        self.folder = folder
        self._cache = {}

    def headings(self, doc):
        """The set of `## ` heading texts of the doc, or None when the doc does not exist."""
        if doc not in self._cache:
            path = os.path.join(self.folder, doc)
            if not os.path.isfile(path):
                self._cache[doc] = None
            else:
                with open(path, encoding="utf-8") as handle:
                    lines = handle.read().split("\n")
                fence = None
                found = set()
                for line in lines:
                    fenced = FENCE.match(line)
                    if fence is not None:
                        if fenced and fenced.group(1)[0] == fence:
                            fence = None
                    elif fenced:
                        fence = fenced.group(1)[0]
                    elif line.startswith("## "):
                        found.add(squash(line[3:]))
                self._cache[doc] = found
        return self._cache[doc]


def check_text(text, ways):
    """(citation count, [(line, label)] for each that does not resolve)."""
    count = 0
    missing = []
    for line, doc, headings in citations(text):
        have = ways.headings(doc)
        if not headings:
            count += 1
            if have is None:
                missing.append((line, doc))
            continue
        for heading in headings:
            count += 1
            if have is None or heading not in have:
                missing.append((line, "%s, *%s*" % (doc, heading)))
    return count, missing


def collect(paths):
    files = []
    for path in paths:
        if os.path.isdir(path):
            for folder, dirs, names in os.walk(path):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                files.extend(os.path.join(folder, n) for n in sorted(names) if n.lower().endswith(".md"))
        elif os.path.isfile(path):
            files.append(path)
        else:
            raise OSError("no such file or folder: %s" % path)
    return files


def read(path):
    with open(path, "rb") as handle:
        try:
            return handle.read().decode("utf-8").replace("\r\n", "\n")
        except UnicodeDecodeError as error:
            raise OSError("%s: not UTF-8 (%s)" % (path, error))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="cite_check.py",
        description="Report each citation of a way in Markdown files that does not resolve.",
    )
    parser.add_argument("--ways", default=DEFAULT_WAYS, metavar="folder",
                        help="the folder of ways (default: the ways folder of this tool's own product)")
    parser.add_argument("paths", nargs="+", metavar="file-or-folder")
    args = parser.parse_args(argv)  # exits with 2 on a usage error
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8", newline="\n")
    try:
        if not os.path.isdir(args.ways):
            raise OSError("no such folder of ways: %s" % args.ways)
        ways = Ways(args.ways)
        total = 0
        bad = 0
        for path in collect(args.paths):
            count, missing = check_text(read(path), ways)
            total += count
            bad += len(missing)
            for line, label in missing:
                print("%s:%d: %s: not found" % (path, line, label))
    except OSError as error:
        print("cite_check.py: %s" % error, file=sys.stderr)
        return 2
    print("cite-check: %d citation%s, %d not found" % (total, "" if total == 1 else "s", bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
