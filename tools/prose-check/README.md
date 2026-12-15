# The prose check

A small command-line tool that checks writing against the style in [ways/writing.md](../../ways/writing.md). It uses
only the Python standard library. It is the thing that holds *Plain English*, *Lines and endings* and *Pages* in that
doc.

## What it checks, and why

For a `.md` file, and for any other text file named on the command line, each of these is reported with file, line,
column and a short excerpt:

- `em-dash`: U+2014. *Plain English*: no em dashes anywhere.
- `en-dash`: U+2013. *Plain English*: no en dashes anywhere.
- `curly-quote`: U+2018, U+2019, U+201C, U+201D. *Plain English*: quotation marks only for a person's own words, and
  these are the curly forms that an editor puts in without being asked.
- `carriage-return`: a CR. *Lines and endings*: LF only; see also
  [checks-before-changes.md](../../ways/checks-before-changes.md), *On a Windows machine*.
- `vertical-tab`: U+000B, the mark of a halved backslash (a written `\\v` that reached Python as `\v`); same section.
- `control-char`: any other character below U+0020 but a tab, or U+007F, in any text: what a lost backslash leaves
  (a written `\\20` or `\\a` that reached Python as an escape); same section.
- `tab`: a tab in Markdown outside fenced code: a written `\\t` that reached Python as a tab; same section. A tab in
  fenced code, or in any other file, is not a finding.
- `long-line`: a line over 120 characters. *Lines and endings*: at most 120, tables included.
- `future-stamp`: with `--staged` only, in the lines the staged commit adds, a `~HH:MM` stamp (read as UTC) from 1 to 60
  minutes later than the clock, counted forward across midnight. A stamp of a past event is never later than now; one
  more than 60 minutes later reads as an earlier day's and passes. A date beside the stamp gives it its day: an ISO
  date (`2026-12-14`) or a day and a month in words (`14 December`, `December 14, 2026`; the clock's year when none is
  written) that ends at most 16 characters before it, with no other stamp between, so `his word of 14 December ~02:19`
  is that day's, and today's date is counted to the minute. A file that says in its first 10 lines that it is not
  edited by hand (`Not edited by hand`, `never edit this file by hand`, `@generated`, `do not edit`) is a script's:
  its stamps are its holder's, and are not read.
  [working-with-a-person.md](../../ways/working-with-a-person.md), *Read the clock before any stamp*.

Text inside a fenced code block is still checked for dashes and control characters, but not for line length. The
length is counted in characters, not bytes, and without the CR.

For an `.html` file the tool takes the visible text first (comments, scripts and styles removed, tags turned into line
breaks, entities unescaped) and runs the dash, quote and control checks on it, with no line-length check. It also
reports `raw-markdown` that a page builder left behind (*Pages* in `writing.md`): `**`, a backtick, `](`, a heading
mark at a line's start, and `*text*` emphasis. Lines and columns for a page are in the visible text, not the source.

With `--quotes`, every span in straight double quotation marks in a `.md` file is also listed, across line breaks, so a
person can confirm each is a quote of someone's own words (`writing.md`, *Plain English*). A listing is information:
it never changes the exit code. Quotation marks are paired in order; a last one left over is listed as
`quote-unpaired`. Fenced code blocks are left out of the listing.

## Output and exit code

One line per finding, `file:line:column: kind: excerpt`, then one count line. In an excerpt the marked characters are
spelled out (`<U+2014>`, `\r`, `\v`), so the output itself holds none of them.

| Exit code | Meaning |
|---|---|
| 0 | nothing found (quotes listed or not) |
| 1 | something found |
| 2 | usage error, a missing path, or a file that is not UTF-8 |

## How to run it

1. Work from the root of a clone of this repository (the folder holding `pyproject.toml`); python is run through uv
   only.
2. Run the tool on files, folders or both. A folder means every `.md` and `.html` file under it, skipping `.git`,
   `.venv` and `node_modules`:

   ```
   uv run --project <ways clone> python -X utf8 -I tools/prose-check/prose_check.py README.md ways
   ```

3. Add `--quotes` to list the double-quoted spans as well, and read each one: it should be a person's own words.
4. Read the exit code as it is, not through a pipe that hides it. Fix each finding by hand in the file, then run again.
5. To run the tool's own tests:

   ```
   uv run --project <ways clone> python -X utf8 -I -m unittest discover -s tools/prose-check
   ```

### As a pre-commit hook: every rule on the lines a commit adds

`--staged` takes no paths and runs from inside the repository. It reads the staged diff and runs every rule on the lines
the commit adds, so a project can refuse, for any agent or person, a line the writing rules forbid. Each finding is on
an added line only: a line the commit leaves alone never fails it, so a file whose old lines are past 120 characters can
still be committed. What a line is judged by is read from the whole staged file (`git show :<path>`), so a line inside a
fenced block in Markdown is judged as it is in a whole file.

- A `.md` file: every rule, as for a whole file (dashes, curly quotes, carriage returns, vertical tabs, control
  characters, and line length and tabs outside fences) and `future-stamp`.
- Any other text file (an `.html` file too, read as source, not as visible text): the dashes, curly quotes, carriage
  returns, vertical tabs, control characters and `future-stamp`; no line length, and a tab is not a finding.
- A binary file, or a file that is not UTF-8: none. A deleted file or a submodule adds no lines.
- Files named as generated are left out. A project names them in `.prose-check-ignore` at the repository's root, one
  glob per line, `#` for a comment; no file means nothing is ignored. The file is read from the working tree. A glob
  with no `/` is matched against a file's name in any folder (`*.gen.md`); one with a `/` is matched against the whole
  path from the root, and a `*` in it also crosses folders (`built/*`).

Output is as for files, `file:line:column: kind: excerpt` with paths from the repository's root, then a count line.
Exit code 1 refuses the commit; 2 means git could not be read. A time planned within the next hour that is written with
a `~` is refused too: write the plan's time without the `~`.

A project that wants this at each commit keeps a `.githooks/pre-commit`, runs `git config core.hooksPath .githooks`
once in each clone, and has each clone say where the ways' clone is with `git config ways.root <path>`:

```
#!/bin/sh
root=$(git config ways.root)
if [ -z "$root" ]; then
    echo "pre-commit: set the ways clone first: git config ways.root <path to the ways clone>" >&2
    exit 1
fi
exec uv run --project "$root" python -X utf8 -I "$root/tools/prose-check/prose_check.py" --staged
```

The hook's exit code is the tool's, so the commit is refused on 1 and on 2. On Windows, git runs the hook with its own
shell, so the file needs no execute bit and its line endings must be LF.

`-X utf8` makes Python's own text handling UTF-8 on Windows; `-I` keeps a stray file in the current folder from being
imported in place of the standard library.
