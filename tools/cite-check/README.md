# The cite check

A small command-line tool that finds each citation of a way in a project's Markdown files and reports any that does not
resolve. It uses only the Python standard library and never writes. A project's page of how a session works cites the
general ways by doc and heading ([the-record.md](../../ways/the-record.md), *A project's page of how a session works*);
this is the thing that tells it when a way has been renamed or retired under the page.

## What it checks, and why

A citation is the doc in backticks, then a comma and one or more headings in italics, joined by *and* or commas. For
example, the page of a project might hold the words: `ways/the-record.md`, *A project's STATE* and *Retiring a way*.
Only docs in `ways/` are read; a citation of `principles.md` is not checked.

- A heading resolves when that doc has a `## ` heading with exactly that text.
- A doc cited with no heading resolves when the doc exists.
- A paragraph's lines are joined with spaces before matching, so a citation and its headings may wrap across a line
  break.
- Text inside a fenced code block is not read, in the files checked or in the ways.

Each heading is one citation, so the example above is two. A doc that does not exist fails each citation of it.

## Output and exit code

One line for each citation that does not resolve, `file:line: <doc>, *<heading>*: not found` (for a doc cited alone,
`file:line: <doc>: not found`), where the line is the one on which the doc's name stands. Then one count line,
`cite-check: N citations, M not found`.

| Exit code | Meaning |
|---|---|
| 0 | every citation resolves (or there are none) |
| 1 | at least one does not |
| 2 | usage error, a missing path or folder of ways, or a file that is not UTF-8 |

## How to run it

1. Work from the root of a clone of this repository (the folder holding `pyproject.toml`); python is run through uv
   only. In a session with the plugin enabled, `<the plugin's folder>/bin/ways-cite-check <path>...` does the same.
2. Run the tool on files, folders or both. A folder means every `.md` file under it, skipping `.git`, `.venv` and
   `node_modules`:

   ```
   uv run --project <ways clone> python -X utf8 -I tools/cite-check/cite_check.py docs
   ```

3. `--ways <folder>` says where the ways are. It defaults to the `ways` folder of the product this tool is in.
4. Read the exit code as it is, not through a pipe that hides it. Fix each finding by hand, then run again.
5. To run the tool's own tests:

   ```
   uv run --project <ways clone> python -X utf8 -I -m unittest discover -s tools/cite-check
   ```
