# The rewrap tool

A small command-line tool that rewraps one Markdown list item or paragraph to 120 characters, the length
[ways/writing.md](../../ways/writing.md), *Lines and endings*, allows. It uses only the Python standard library. It is
for the line the [prose check](../prose-check/README.md) reports as `long-line`: after an edit makes an item longer, the
tool joins the item and fills it again, so nobody counts columns by hand or breaks a link to make it fit.

## What it does

- It finds the item or paragraph by a line number or by the text its first line starts with, and rewraps only that.
  Every other byte of the file stays as it was, the final newline (or its absence) too.
- The first line keeps its marker (`- `, `* `, `+ `, `1. `, `1) `) and its indent. The lines after it are indented to
  where the first line's text begins, so a `- ` item continues under two spaces and a `1. ` item under three. A
  paragraph keeps its own indent on every line.
- Lines are filled as full as 120 characters allow, never past it. A word is never broken. An inline code span (with its
  spaces), a link or an image (`[text](url)`, `[text][ref]`) and any punctuation joined to them move as one word. A word
  longer than 120 characters stands alone on its line.
- The file is read and written as UTF-8 bytes; LF endings are kept as they are. A block with a carriage return is
  refused, not changed.

## Which lines are the item

- `--line N` takes any line of the item or paragraph, its first or a later one; the tool walks up to the first.
- `--start "..."` takes the text the first line starts with, matched against the line with or without its marker and
  indent (`--start "- Add"` and `--start "Add"` both find `- Add the tool`). It must match exactly one line; none, or
  more than one, is refused with the count. A line inside a fenced block is never matched.
- The item ends before the next line that starts a list item (at the same or a lesser indent; a deeper item is a nested
  item with a structure of its own, so it ends the block too), a blank line, a heading, or a fence, or at the end of the
  file.
- Refused, with nothing written: a blank line, a heading, or a line in a fenced block named by
  `--line`; a table row or a quotation; an item whose lines end in a hard break (two spaces, or a backslash), which
  joining would lose.

## How to run it

Work from the root of a clone of this repository; python is run through uv only:

```
uv run --project <ways clone> python -X utf8 -I tools/rewrap/rewrap.py <file.md> --line 42
uv run --project <ways clone> python -X utf8 -I tools/rewrap/rewrap.py <file.md> --start "- Add the tool"
```

It prints `rewrap: lines A-B rewrapped` (or `already as they would be`) and exits 0. When nothing was done it says why
on standard error and exits 2. Read the change with `git diff` before it is committed.

To run the tool's own tests:

```
uv run --project <ways clone> python -X utf8 -I -m unittest discover -s tools/rewrap
```
