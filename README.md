# Ways

Ways are ways of working for a person and the agent sessions that work with them. They are plain Markdown, one decision
to a way, held apart from any one project so that each project can use them and cite them.

What you get is a session that quotes you as you said it, asks you choices you can answer, says what it checked and
what it did not, and leaves a record the next session can pick up. It works in Claude Code, Gemini CLI, Antigravity,
Grok Build, Codex and opencode.

## What a session does differently

One case, as the session goes without the ways and with them. More are in [the worked example](docs/worked-example.md),
which follows a project from its install to its second session.

### Their words, exactly

*Doc:* [ways/working-with-a-person.md](ways/working-with-a-person.md), *Their words, exactly*.

You say: maybe we could drop the old login page. The session's notes then say you decided to drop it, in quotation
marks, as if you had said so.

- **Without it,** a reading of what you said is put in quotation marks, and is later taken as your decision, though you
  may not have decided it.
- **With it,** quotation marks hold only your verbatim words, hedges kept, so the note says maybe we could drop it. A
  reading of your words, or a decision recorded from them, is marked *proposed*, or as the agent's reading (for
  example *Claude's reading*).

## Install

Pick your harness. Each page has the same headings: *Install*, *What you get*, *What differs*, *Take a release and
pin*, *Tried*. Read *What installing brings into a session* below first.

| Harness | What it gets |
|---|---|
| [Claude Code](install/claude-code.md) | All five: core, time, docs, two agents, pin |
| [Gemini CLI](install/gemini-cli.md) | An extension with hooks, skills and agents; its pin is by tag |
| [Antigravity](install/antigravity.md) | Skills and the time at each message; some parts unknown (see its page) |
| [Grok Build (formerly Cursor)](install/grok-build.md) | Skills, agents and the core; no time at each message |
| [Codex](install/codex.md) | Skills, the core, the time and agents, from its docs and not tried |
| [opencode](install/opencode.md) | Skills, the core and agents; the time is untested |

On a shared machine, and for the pin of a node: [install/on-a-node.md](install/on-a-node.md). An agent of a harness
not in the table takes the ways by pointing its standing instructions at [hooks/core.md](hooks/core.md) and
[index.md](index.md).

### What installing brings into a session

- **At the start of every session,** the plugin's hook prints [hooks/core.md](hooks/core.md), about 940 words of
  always-on ways, into the session; **with each of the person's messages,** a second run prints the UTC time. Both are
  one small Python script, [bin/ways-hook](bin/ways-hook), standard library only, run through `uv` (about 0.3 s a run);
  they need `uv` on the path. They run nothing else and fetch nothing. Read that file and the script before you
  install.
- **A skill per doc:** each skill's short description, its doc's *Read when:* line, is loaded too. Its body lists its
  doc's ways, each with its moment and question, and points to the doc, which a session reads when the work touches that
  area.
- **Two agents** a session can hand work to, each built from a way's own list: `fresh-check`, which reads a design
  cold before it goes to the person ([agents/fresh-check.md](agents/fresh-check.md)), and `piece`, which carries the
  common rules for a piece of work, so a brief holds only the piece's own part ([agents/piece.md](agents/piece.md)).
- **The tools** under `tools/` are never run by the plugin, only by hand. `tools/costs` reads the user's own Claude
  Code session transcripts, on their own machine, to measure what a session spent; given a key, its weekly report also
  asks OpenRouter for the account's spend. Pages built by `tools/review-pages` load two fonts from Google Fonts when
  opened online.
- An update replaces all of this with the new release's. Nothing updates by itself: a marketplace added this way is
  updated only when someone runs the update on [the install page](install/claude-code.md), or turns on its
  auto-update.

How to report a security problem: [SECURITY.md](SECURITY.md).

## Reading path

Start with three, in this order. Each is a short read, and together they are most of what a session does with you.

1. [working-with-a-person.md](ways/working-with-a-person.md): how a session listens, answers and quotes you.
2. [decisions-and-designs.md](ways/decisions-and-designs.md): how a choice is put to you and your word recorded.
3. [the-record.md](ways/the-record.md): where each fact is kept, and a project's STATE.

Then:

- [docs/worked-example.md](docs/worked-example.md): a project that takes the ways, from install to its second session.
- [docs/how-to-read-a-way.md](docs/how-to-read-a-way.md): how a way is written, and the terms.
- [index.md](index.md): every way by its moment and question, built from the docs; the other twelve docs in
  [ways/](ways/) are read when their moment comes.
- [principles.md](principles.md): why the ways are so.
- [tools/README.md](tools/README.md): the tools that hold the ways, run by hand.

**For your agent:** the always-on ways are [hooks/core.md](hooks/core.md), and the way for every other moment is in
[index.md](index.md); each install page says how its harness puts them in front of a session.

## About this repository

This repository only receives releases; it is never edited by hand. What changed in each release:
[CHANGELOG.md](CHANGELOG.md). It is free to use under the MIT licence ([LICENSE](LICENSE)). No support is promised;
ideas and corrections are welcome as issues ([CONTRIBUTING.md](CONTRIBUTING.md)). It is not related to
`aaronsb/agent-ways`, which also calls its guidance *ways*.
