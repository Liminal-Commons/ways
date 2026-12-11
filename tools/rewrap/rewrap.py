"""Rewrap one Markdown list item or paragraph to 120 characters, and change nothing else in the file.

Usage: rewrap.py <file.md> --line N
       rewrap.py <file.md> --start "text the first line starts with"

Exit code: 0 when done (also when the item is already as it would be), 2 when nothing was done and why is printed.
Standard library only. The file is read and written as UTF-8 bytes, so its line endings stay as they are.
"""

import argparse
import re
import sys

WIDTH = 120

ITEM = re.compile(r"^(?P<indent> *)(?P<marker>(?:[-*+]|\d{1,9}[.)]))(?P<gap> +)(?P<text>\S.*)$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]|$)")
LINK = re.compile(r"!?\[(?:[^\[\]\\]|\\.)*\](?:\([^)\n]*\)|\[[^\]\n]*\])")


class Refused(Exception):
    """A reason nothing was done."""


def fence_flags(lines):
    """For each line, whether it is a fence line or inside a fenced block."""
    flags = []
    state = None
    for line in lines:
        found = FENCE.match(line)
        if state is None:
            if found:
                state = (found.group(1)[0], len(found.group(1)))
                flags.append(True)
            else:
                flags.append(False)
        else:
            flags.append(True)
            if found and found.group(1)[0] == state[0] and len(found.group(1)) >= state[1] \
                    and not found.group(2).strip():
                state = None
    return flags


def is_plain(lines, flags, i):
    """A line of running text: not blank, not a heading, not in or on a fence."""
    return 0 <= i < len(lines) and lines[i].strip() != "" and not flags[i] and not HEADING.match(lines[i])


def find_start(lines, flags, line=None, start=None):
    """The index of the first line of the item or paragraph asked for."""
    if line is not None:
        i = line - 1
        if not 0 <= i < len(lines):
            raise Refused("line %d is not in the file (it has %d lines)" % (line, len(lines)))
        if not is_plain(lines, flags, i):
            raise Refused("line %d is blank, a heading, or in a fenced block" % line)
        while not ITEM.match(lines[i]) and is_plain(lines, flags, i - 1):
            i -= 1
        return i
    hits = []
    for i, text in enumerate(lines):
        if not is_plain(lines, flags, i):
            continue
        item = ITEM.match(text)
        if text.lstrip().startswith(start) or (item and item.group("text").startswith(start)):
            hits.append(i)
    if len(hits) != 1:
        raise Refused("%d lines start with that text, and exactly one must" % len(hits))
    return hits[0]


def find_end(lines, flags, first):
    """One past the index of the block's last line."""
    end = first + 1
    while is_plain(lines, flags, end):
        # A new list item ends it at the same or a lesser indent; a deeper one is a nested item with a structure of
        # its own, which joining would destroy, so it ends the block too.
        if ITEM.match(lines[end]):
            break
        end += 1
    return end


def tokens(text):
    """The words of text. An inline code span, a link (or an image) and the words glued to them are not broken."""
    out = []
    current = ""
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == " ":
            if current:
                out.append(current)
                current = ""
            i += 1
        elif ch == "`":
            run = len(text[i:]) - len(text[i:].lstrip("`"))
            close = text.find("`" * run, i + run)
            while close != -1 and text[close + run:close + run + 1] == "`":
                close = text.find("`" * run, close + run + 1)
            if close == -1:
                current += text[i:i + run]
                i += run
            else:
                current += text[i:close + run]
                i = close + run
        elif ch in "[!":
            found = LINK.match(text, i)
            if found:
                current += found.group(0)
                i = found.end()
            else:
                current += ch
                i += 1
        elif ch == "\\" and i + 1 < len(text):
            current += text[i:i + 2]
            i += 2
        else:
            current += ch
            i += 1
    if current:
        out.append(current)
    return out


def wrap(words, first_prefix, rest_prefix, width=WIDTH):
    """Greedy filling. A word longer than the width stands on a line of its own."""
    lines = []
    current = first_prefix
    empty = True
    for word in words:
        if empty:
            current += word
            empty = False
        elif len(current) + 1 + len(word) <= width:
            current += " " + word
        else:
            lines.append(current)
            current = rest_prefix + word
    lines.append(current)
    return lines


def rewrap_block(block):
    """The block's lines, rewrapped. Raises Refused for a block this tool will not touch."""
    if any("\r" in line for line in block):
        raise Refused("the item has carriage returns; this tool keeps LF files only")
    for line in block:
        if line.startswith(("|", ">")) or line.lstrip().startswith(("|", ">")):
            raise Refused("a table row or a quotation is not a paragraph or a list item")
    for line in block[:-1]:
        if line.endswith("  ") or line.endswith("\\"):
            raise Refused("the item has a hard line break, which joining would lose")
    item = ITEM.match(block[0])
    if item:
        first_prefix = item.group("indent") + item.group("marker") + item.group("gap")
        rest_prefix = " " * len(first_prefix)
        body = [item.group("text")] + [line.strip() for line in block[1:]]
    else:
        indent = block[0][:len(block[0]) - len(block[0].lstrip(" "))]
        first_prefix = rest_prefix = indent
        body = [line.strip() for line in block]
    return wrap(tokens(" ".join(body)), first_prefix, rest_prefix)


def rewrap(source, line=None, start=None):
    """The source with one item or paragraph rewrapped. Returns (new source, first line, last line), 1-based."""
    lines = source.split("\n")
    flags = fence_flags(lines)
    first = find_start(lines, flags, line, start)
    end = find_end(lines, flags, first)
    new = rewrap_block(lines[first:end])
    return "\n".join(lines[:first] + new + lines[end:]), first + 1, end


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="rewrap.py", description="Rewrap one Markdown list item or paragraph to %d characters." % WIDTH)
    parser.add_argument("file")
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--line", type=int, metavar="N", help="a line of the item or paragraph (its first or any later)")
    which.add_argument("--start", metavar="TEXT", help="the text its first line starts with; one line must match")
    args = parser.parse_args(argv)
    try:
        with open(args.file, "rb") as handle:
            raw = handle.read()
        source = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print("rewrap.py: %s: %s" % (args.file, error), file=sys.stderr)
        return 2
    try:
        result, first, end = rewrap(source, args.line, args.start)
    except Refused as error:
        print("rewrap.py: %s" % error, file=sys.stderr)
        return 2
    if result == source:
        print("rewrap: lines %d-%d already as they would be" % (first, end))
        return 0
    with open(args.file, "wb") as handle:
        handle.write(result.encode("utf-8"))
    print("rewrap: lines %d-%d rewrapped" % (first, end))
    return 0


if __name__ == "__main__":
    sys.exit(main())
