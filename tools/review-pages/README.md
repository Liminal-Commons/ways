# Review pages

Builders for the pages a person reviews as Claude artifacts. The `.md` stays the source; a page is rebuilt from it
and republished. The way they serve is [decisions-and-designs.md](../../ways/decisions-and-designs.md), *A page for
their review*; where a page's link is kept is [the-record.md](../../ways/the-record.md).

## What each file does

- `build_doc.py`: any `.md` doc as a page: a header strip, a nav, and one band per `## ` section. The strip holds what
  waits on the person, from a one-paragraph file, or from the project's STATE (see step 2). A fenced code block
  (three backticks) comes out as a `<pre>` with its text escaped and its lines kept.
- `build_desk.py`: the review desk, built from a project's STATE: what needs the person's word, the Costs paragraph,
  what was decided lately and the trials under way. STATE is read by the section numbers of
  [the-record.md](../../ways/the-record.md): 2 decisions, 4 waiting, 5 next. Never edit the desk by hand. After the
  desk is written it prints the findings of the [state check](../state-check/README.md) on the same STATE; they never
  change its exit code.
- `build2.py`: the helpers both import (markdown to HTML, STATE sections, the page head). It is not run itself.
- `head.html`: the shared page head and styles.
- `shot_el.py`: a 500 px capture of one element of a built page, to look at it before publishing.

Every page gets `<meta name="claude:search" content="...">` right after its `<title>`: two to four plain sentences,
under 600 characters, saying what the page is. `build_doc.py` writes it from the doc's title and opening paragraph;
`build_desk.py` from the desk's title, a sentence of what the desk lists, and what waits on the person.

## Steps

Run only through `uv run`, from the ways clone, with `python -X utf8 -I`. Write `<ways>` for the clone's path and keep
the built pages outside any repository (a scratch folder).

1. Build the page, the doc or the desk:

       uv run --project <ways> python -X utf8 -I tools/review-pages/build_doc.py <doc.md> <out/index.html> \
           tools/review-pages/head.html <strip.txt> "<by>"
       uv run --project <ways> python -X utf8 -I tools/review-pages/build_desk.py <STATE.md> <out/index.html> \
           tools/review-pages/head.html "<by>"

   `<by>` is who builds the page, the session's name. The page's header says it beside the time it was built, which
   the tool reads from the clock: a time typed by a session drifts.
2. For `build_doc.py`, the strip: `<strip.txt>` is a file holding the header's paragraph (a first line `# Title`
   gives the page its own title). To take it from the project's STATE instead, write `STATE` in place of the file and
   add `--state <STATE.md>`: the header is then the item in section 4 whose `- Source:` line names the doc, or, once
   decided, the newest section 2 entry that names it.
3. Look before you publish: capture the parts that changed (the first run needs Chrome, and playwright is brought in
   for the run, not added to the project):

       uv run --no-project --with playwright python -X utf8 tools/review-pages/shot_el.py <out/index.html> \
           "<css selector>" <out.png>

   The machine's rule is kept: the browser uses one fixed profile folder, `ways-review-pages-browser` in the system
   temp folder (another with `--profile <folder>` before the page), not a new one each run, and it is closed when the
   run ends, a failed run too. The tool's tests, which start no browser:
   `uv run --project <ways clone> python -X utf8 -I -m unittest discover -s tools/review-pages`.

   For example `"pre"` for a code block, `".strip"` for the header, `".stack"` for a table.
4. Check the visible text of the page (the text a reader sees, not the HTML): no em or en dashes, no raw markdown (a
   stray `**`, backtick, `](` or a heading mark), no secrets or people's data
   ([writing.md](../../ways/writing.md), *Pages*). The prose check does this on the built page
   ([tools/prose-check/](../prose-check/README.md)); secrets and people's data are checked by reading.
5. Publish the built `index.html` as a Claude artifact private to the person: with the artifact tools, `publish_files`
   with `as: index.html` for a new page, or a republish with the slug and the live version. Give the person the link.
6. Record the page's link, slug and version where the project registers its pages (for example a
   `pages/README.md` of its own; for a proposal, its own record of what changed), in the same commit as the doc.

## Notes

- Pages set in `head.html` load two fonts from Google Fonts when opened online; offline the system fonts are used.
- The desk knows two group names of a STATE's section 4, `Needs his word` and `Coming to him`, and says them to the
  reader as `Needs your word` and `Coming to you`; a group of another name still gets its band.
