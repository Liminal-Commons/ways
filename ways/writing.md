# Writing

How anything here, in a project's docs, in code comments, in commit messages or to the person, is written. How a message
to the person is shaped is [working-with-a-person.md](working-with-a-person.md), *Messages*. How to read a way:
[how to read a way](../docs/how-to-read-a-way.md).

*Read when:* writing any doc, comment, commit message or page.

## Plain English

- *When:* writing any doc, comment, commit message, page or reply
- *Settles:* in what words and marks do I write?
- *Answer:*
  1. Short sentences in plain words. A term of the project's is used once it is defined, and a working name is marked
     as one.
  2. No em dashes and no en dashes, anywhere: use a colon, a semicolon, a comma or a new sentence.
  3. Quotation marks as [working-with-a-person.md](working-with-a-person.md), *Their words, exactly*, says. A
     heading, a title or a term is set in italics or code.
- *Why:* the reader meets the words with no one to ask; a plain mark (a colon, a straight quotation mark) is read the
  same by every tool.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *See also:* [working-with-a-person.md](working-with-a-person.md), *Their words, exactly*, for quotation marks
- *Since:* 2026-12-08
- *Held by:* the prose check (below), for dashes and curly quotation marks; the fresh check's lenses, for terms, where
  a fresh check is called ([reviewing-and-landing.md](reviewing-and-landing.md))

## Lines and endings

- *When:* writing prose, a comment or code; setting up a repository
- *Settles:* what line endings and line length apply?
- *Answer:*
  1. Lines of at most 120 characters, in prose, comments and code, tables included: a table too wide becomes a list.
  2. LF line endings, set for the whole repository in `.gitattributes` (`* text=auto eol=lf`).
  3. On Windows, see [checks-before-changes.md](checks-before-changes.md), *On a Windows machine*.
  4. An item or paragraph an edit made too long is filled again by the rewrap tool
     ([tools/rewrap/](../tools/rewrap/README.md)), which keeps the item's structure and says which lines it changed.
- *Why:* a long line hides in a diff and a review page; mixed endings turn every line into a change; a rewrap by hand
  or by a scratch helper once swallowed the next items.
- *Serves:* none
- *Since:* 2026-12-08
- *Held by:* `.gitattributes`; the prose check; the rewrap tool

## Pages

- *When:* about to publish a page
- *Settles:* what is checked in a page's text before it is published?
- *Answer:* Check its visible text for dashes and raw markdown (stray `**`, backticks, `](`, heading marks), which a
  builder can leave behind.
- *Why:* a page is read by people who never see the source; a leftover mark looks like a mistake and cannot be
  mended after it is out.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *Within:* [writing.md](writing.md), *Plain English*
- *Since:* 2026-12-08
- *Held by:* the prose check, run on the built page (below)

## The prose check

- *When:* about to run the prose check, or wondering what it covers
- *Settles:* what does the prose check hold, and where is it described?
- *Answer:* `tools/prose-check/prose_check.py` checks a doc, and a page's visible text, against this doc, and lists
  every quoted span for a person to confirm. What it checks and how to run it: its
  [README](../tools/prose-check/README.md). Its hook reads the files a commit stages, not the commit's message or a
  message to a peer: before they go, their quotation marks get a second look by hand against
  [working-with-a-person.md](working-with-a-person.md), *Their words, exactly*.
- *Why:* a tool held in one place is read in one place; when it runs is the commit's check.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *Within:* [writing.md](writing.md), *Plain English*
- *See also:* [checks-before-changes.md](checks-before-changes.md), *The whole check before every commit*, for when it
  runs
- *Since:* 2026-12-08
- *Held by:* the tool and its tests

## Retired

None yet.
