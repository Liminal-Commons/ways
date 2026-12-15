# A worked example: a project takes the ways

One small project, followed from its install to its second session. The names of its files and folders are examples;
each way is written out in full in the doc each step names. The excerpts of a STATE and of a choice are real: they are
from the repository these ways are kept in, where the person is called *the person* here.

## 1. The project takes the ways

The project installs the ways for its harness ([the install pages](../README.md#install)) and adds one line to its
entry file (`CLAUDE.md`, `AGENTS.md` or `GEMINI.md`): the general ways of working are `Liminal-Commons/ways`; this file
and the project's own docs hold only what is the project's. From then on a session starts with the always-on ways
([hooks/core.md](../hooks/core.md)) and finds the doc for any other moment by [index.md](../index.md).

```text
your-project/
  CLAUDE.md or AGENTS.md  one line: the general ways are Liminal-Commons/ways
  STATE.md                the project's STATE: an opening, then numbered sections
    opening                 last updated, where to resume, how it is kept true
    1. Aims                 what you want, in your words
    2. Decisions            your words, dated, newest first
    3. What runs            only what runs now (left out where nothing runs)
    4. Waiting on you       one item each, until you answer
    5. Next                 the path ahead, with an estimate for each piece
  proposals/              the designs put to you, each with its answer
  docs/how-a-session-works.md   the project's own ways, and where each fact is kept
```

The STATE is shaped by [the-record.md](../ways/the-record.md), *A project's STATE*; the designs by
[decisions-and-designs.md](../ways/decisions-and-designs.md), *A design for their word*; the page of how a session
works by [the-record.md](../ways/the-record.md), *A project's page of how a session works*.

## 2. The first session: their words, exactly

*Doc:* [working-with-a-person.md](../ways/working-with-a-person.md), *Their words, exactly*.

The person says: maybe we could drop the old login page. Without the ways, the session's notes later say the person
decided to drop it, in quotation marks, as if they had said so. With them, quotation marks hold only the verbatim
words, hedges kept, so the note says maybe we could drop it. A reading of their words, or a decision recorded from
them, is marked *proposed*, or as the agent's reading (for example *Claude's reading*).

## 3. A choice put to the person, and the answer recorded

*Docs:* [decisions-and-designs.md](../ways/decisions-and-designs.md), *A choice put to the person*, *Record a decision
only where their words name it* and *Recording their word*.

The session comes to a fork it must not settle alone. It puts the choice in one shape, each option with what it means
in practice, and says which it recommends and why. This is a real one (`ways 144`):

```text
ways 144: a pin is a tag of the ways' clone where a harness has no pin of its own.
- (a) Now. Recommended. In practice: on Antigravity, Grok Build, Codex and opencode, taking a release is checking out
  the new tag in the node's clone, and shared-nodes.md says so.
- (b) Leave the way, and say it on the install pages. In practice: the way names only the plugin's pin, and four
  pages describe a pin the way does not.
```

The person answers, in their own words: "For Ways 144, I accept the recommendation." That answers this question and no
other; any question the answer did not name is asked again. The session then records the word where the record keeps
decisions, section 2 of the STATE, newest first, with the time, the words whole, and what was decided. A shorter real
entry:

```text
- **2026-12-15, ~03:47 UTC (Cursor is Grok Build):** "Note cursor has been rebranded grok build". So the harness of
  the ~03:38 list named Cursor is Grok Build in the ways' docs, "formerly Cursor" once where first named; its folders
  may still be `.cursor/`.
```

The quotation marks hold the person's words; everything after them is the session's reading, and says what it changes.

## 4. A check before a change, and no more claimed than was checked

*Docs:* [checks-before-changes.md](../ways/checks-before-changes.md), *Claim no more than was checked* and *A check
changes only where a decided design replaces it*.

The person asks for a fix, and the project has a set of tests. Without the ways, the session says done after running
some of the tests, or after a command whose failure it did not read, and a failing test is bent until it passes, which
proves nothing. With them, the session runs the checks that cover what it changed, reads each result as it is, and
says what was not run and what still fails. It changes an existing check only where a decided design replaces what it
asserts, and names each such change, with why, in its report.

## 5. What the session leaves behind

Before it ends, the session brings the STATE up to date ([the-record.md](../ways/the-record.md), *Tracking first,
lightly*): the opening says when it was last updated and where to resume, and a decision's entry is where the person's
word is. This is the opening of the STATE of this repository, as it stood after the decision above:

```text
- **Last updated:** 2026-12-15 03:57 UTC, by Claude (the person's session): ways 140 to 144 his; the build begun.
- **Resume here:** first, the public product's open issues (...). Now: `ways 140` to `ways 144`, the redesign of the
  product's docs for six harnesses, a design of its own, with v0.16.0 held for it (section 5).
- **Keeping it true:** update this file whenever the person decides something about the ways and at the end of every
  session; commit and push it by path. Section 4 is what waits on them; an item leaves when they answer it.
```

## 6. The next session

A new session has no memory of this one. It starts with the always-on ways, reads the STATE from *Resume here*, and
finds the decision with the person's words and the time, the open items in section 4, and the path in section 5. It
does not ask again what is answered, and it asks what is not.
