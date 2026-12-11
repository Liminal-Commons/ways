# The state check

A small command-line tool that reports where a project's `STATE.md` has left the shape described in
[the-record.md](../../ways/the-record.md), *A project's STATE*. It uses only the Python standard library, and it never
rewrites the file. It is the thing that holds that way's line *Its lengths* and the rule that a design waiting in
section 4 has its entry in the project's proposals set.

## What it checks, and why

Sections are found by their headings, `## 1.` to `## 6.`; a project may leave out section 3. Each of these is reported
as `file:line: kind: detail`:

The limits are the way's, in [the-record.md](../../ways/the-record.md), *A project's STATE*, *Its lengths*; a test
fails if the tool's differ from them.

- `opening`: the lines before the `## 1.` heading, trailing blank lines left out, are more than the way's limit. The way
  asks for a short opening, so that a new conversation reads the top and knows where to resume.
- `section-length`: section 2 or section 5 is over the way's limit, and the section links no history file (a Markdown
  link whose target contains `history`). The heading counts as a line. Past the limit the older part moves to a history
  file that STATE links.
- `no-source`: a `#### ` item in section 4 has no `- Source:` line.
- `source-no-file`: its Source line names no file (link targets and backticked names are read first; where there are
  none, a bare name with an extension is taken; a web address is never a file).
- `source-not-found`: a file it names does not exist, looked for in the STATE file's folder and then its parent.
- `no-proposal`: a file it names has no entry in the project's proposals set: a `proposals.md` beside STATE (or in its
  parent) that mentions the file's name, or, where the file is in a `proposals/` folder beside STATE (or in its
  parent), the file's existing.

The three limits are constants in the tool. The numbers are written in the way, which stays their one holder, and a
test reads the way and fails if the tool's constants differ from it.

## Output and exit code

One line per finding, then a count line, `state-check: N findings`.

| Exit code | Meaning |
|---|---|
| 0 | nothing found |
| 1 | something found |
| 2 | usage error, a missing file, or a file that is not UTF-8 |

The review desk's builder, [build_desk.py](../review-pages/README.md), runs this check on the STATE it reads and
prints the findings after the desk is written. They never change the builder's exit code.

## How to run it

1. Work from the root of a clone of this repository (the folder holding `pyproject.toml`); python is run through uv
   only. In a session with the plugin enabled, `<the plugin's folder>/bin/ways-state-check <STATE.md>` does the same.
2. Run the tool on a STATE file, and read the exit code as it is, not through a pipe that hides it:

   ```
   uv run --project <ways clone> python -X utf8 -I tools/state-check/state_check.py docs/STATE.md
   ```

3. Fix each finding by hand in the file, then run again.
4. To run the tool's own tests:

   ```
   uv run --project <ways clone> python -X utf8 -I -m unittest discover -s tools/state-check
   ```
