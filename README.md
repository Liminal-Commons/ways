# Ways

Ways are ways of working for a person and the agent sessions that work with them: how a session listens and answers,
puts a choice to the person and records their word, keeps the record, checks before it changes anything, delegates,
reviews and lands, spends, learns and writes. With them come the tools that hold them, and a Claude Code plugin that
puts the *always-on* ways (the few that matter in every session) in front of each session at its start. They are held
apart from any one project, so that each project can use them and cite them.

What you get is a session that quotes you as you said it, asks you choices you can answer, says what it checked and
what it did not, and leaves a record the next session can pick up. They are plain Markdown, one decision to a way.

## What a session does differently

Three of the ways, each as the session goes without it and with it. Each case is a small one, for example. Each way is
written out in full in the doc it names.

### 1. Their words, exactly

*Doc:* [ways/working-with-a-person.md](ways/working-with-a-person.md), *Their words, exactly*.

You say: maybe we could drop the old login page. The session's notes then say you decided to drop it, in quotation
marks, as if you had said so.

- **Without it,** a reading of what you said is put in quotation marks, and is later taken as your decision, though you
  may not have decided it.
- **With it,** quotation marks hold only your verbatim words, hedges kept, so the note says maybe we could drop it. A
  reading of your words, or a decision recorded from them, is marked *proposed*, or as the agent's reading (for
  example *Claude's reading*).

### 2. A choice put to you, and your answer recorded

*Docs:* [ways/decisions-and-designs.md](ways/decisions-and-designs.md), *A choice put to the person*, *Record a
decision only where their words name it* and *Recording their word*.

A session needs to know where the project's notes should live. You then answer yes to a list of its suggestions.

- **Without it,** the question arrives bare, and a general yes is taken to cover questions it did not answer.
- **With it,** the choice comes in this shape, and a concern is said once and then your decision is respected:

  ```text
  Choice 3: where do the project's notes live?
  (a) in the repository   In practice: they sit in git beside the code, and a new session finds them.
  (b) in a shared wiki    In practice: you edit them in a browser; a session needs a link and a login.
  Recommended: (a), because a later session reads them without being told where they are.
  ```

  Your answer is written in the project's STATE (its one file of what is decided, shown below) with your words, the
  time and what was decided. It covers only the question it answered; any other question is asked again.

### 3. A check before a change, and no more claimed than was checked

*Docs:* [ways/checks-before-changes.md](ways/checks-before-changes.md), *Claim no more than was checked* and *A check
changes only where a decided design replaces it*.

You ask for a fix, and the project has a set of tests.

- **Without it,** the session says done after running some of the tests, or after a command whose failure it did not
  read, and a failing test is bent until it passes, which proves nothing.
- **With it,** the session runs the checks that cover what it changed, reads each result as it is, and says what was
  not run and what still fails. It changes an existing check only where a decided design replaces what it asserts, and
  names each such change, with why, in its report.

### What a session leaves behind

Because a session's memory does not outlast it, the ways have it write down what should outlive it, each fact in one
place ([ways/the-record.md](ways/the-record.md), *One holder for each fact*). In a project that takes them, that looks
like this (the names of the files and folders are examples). The STATE is shaped by
[ways/the-record.md](ways/the-record.md), *A project's STATE*; the designs by
[ways/decisions-and-designs.md](ways/decisions-and-designs.md), *A design for their word*; the page of how a session
works by [ways/the-record.md](ways/the-record.md), *A project's page of how a session works*.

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

## Install

This repository is a Claude Code plugin, `ways`, and its own marketplace. Read *What installing brings into a session*
below first. Then, on each machine once and in each project that takes the ways:

```text
claude plugin marketplace add Liminal-Commons/ways
claude plugin install ways@liminal-commons --scope project
```

Commit the project's `.claude/settings.json`, and add one line to its CLAUDE.md or AGENTS.md: the general ways of
working are `Liminal-Commons/ways`, through the plugin `ways`; this file and the project's own docs hold only what is
the project's.
What these steps leave out (the clone path, taking a release, a shared machine, an agent of another harness) is in
[Install in full](#install-in-full).

### What installing brings into a session

- **At the start of every session,** the plugin's hook prints [hooks/core.md](hooks/core.md), about 890 words of
  always-on ways, into the session; **with each of the person's messages,** a second prints the UTC time (`date -u`).
  Both need a POSIX shell (Git Bash on Windows). They run nothing else and fetch nothing. Read that file before you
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
  updated only when someone runs the update below, or turns on its auto-update.

How to report a security problem: [SECURITY.md](SECURITY.md).

## The ways

Start with three, in this order. Each is a short read, and together they are most of what a session does with you.

1. [working-with-a-person.md](ways/working-with-a-person.md): how a session listens, answers and quotes you.
2. [decisions-and-designs.md](ways/decisions-and-designs.md): how a choice is put to you and your word recorded.
3. [the-record.md](ways/the-record.md): where each fact is kept, and a project's STATE.

Then the doc for the need in front of you. All 15:

| Doc | What it holds | Read it when |
|---|---|---|
| [working-with-a-person][wp] | How a session works with the person it serves | answering, quoting, stamping a time |
| [decisions-and-designs][dd] | Putting a choice to the person; recording their word | putting them a choice |
| [the-record][tr] | One holder per fact; a project's STATE; how a way is kept and retired | updating STATE |
| [checks-before-changes][cc] | What is read and checked before a change | changing code or a check |
| [shared-nodes][sn] | A shared machine: its owners, rules and traces | on a shared machine |
| [dependencies][de] | When to take a dependency, and keeping dependencies current | adding a dependency |
| [delegating][dl] | Agents with briefs: when, where they work, the brief, the report | handing work to an agent |
| [reviewing-and-landing][rl] | Fresh checks and reviewers; landing work; committing | landing, committing |
| [time-and-cost][tc] | Estimates, the cost ledger, money, where a conversation ends | estimating, spending |
| [learning][le] | Trials, learning loops, the cost-capability ladder, reuse before you make | a trial |
| [peer-working][pw] | A second agent on one project: one writer, the channel, a cold read | a second agent |
| [writing][wr] | How anything here, or written to the person, is written | writing any doc |
| [invariants-and-possibilities][ip] | A project's invariants and possibilities | starting a project's set |
| [law-and-regulation][lr] | Informed choices on the laws that may apply to a project | holding people's data |
| [principles][pr] | The general principles the ways cite | asking why a way is so |

[wp]: ways/working-with-a-person.md
[dd]: ways/decisions-and-designs.md
[tr]: ways/the-record.md
[cc]: ways/checks-before-changes.md
[sn]: ways/shared-nodes.md
[de]: ways/dependencies.md
[dl]: ways/delegating.md
[rl]: ways/reviewing-and-landing.md
[tc]: ways/time-and-cost.md
[le]: ways/learning.md
[pw]: ways/peer-working.md
[wr]: ways/writing.md
[ip]: ways/invariants-and-possibilities.md
[lr]: ways/law-and-regulation.md
[pr]: principles.md

[index.md](index.md) lists every way by its moment and question; it is built from the docs.

**For your agent:** the always-on ways are [hooks/core.md](hooks/core.md), and the way for every other moment is in
[index.md](index.md). The plugin puts both in front of a Claude Code session; an agent of another harness (a program
other than Claude Code that runs an agent) is pointed at the same two files
([An agent of another harness](#an-agent-of-another-harness)).

## How to read a way

- **The person** is whoever the session serves. Where a way gives a number or a setting (about 200 words, the middle
  rung for agents), it is the setting of the person the ways were first written with; a project serving someone else may
  name theirs.
- **The machine** is the computer the session runs on. Where several people's agents share it, it has rules of its
  own (a rules file, and often an alert, a status page, a vulnerability ledger and a guard hook), which come before a
  project's. Such a machine is a *node*.
- **Each way is a decision,** in one shape. Its heading names it. *When:* is the moment a session meets it;
  *Settles:*, the one question it answers, which no other way answers; *Answer:*, what to do; *Why:*, what makes it
  the answer.
- *Serves:* names the principle it applies ([principles.md](principles.md)), or *none*. *Within:* names the larger way
  it helps complete; *See also:*, a decision held elsewhere, with why.
- *Since:* is the date the person decided it, or *proposed* until their word. A later change is in
  [CHANGELOG.md](CHANGELOG.md) and never a second date.
- *Held by:* says what makes a way happen without a session remembering it: a tool, a check or a hook. Where nothing
  does, it says advice.
- Each doc ends with *Retired*: the ways retired or renamed, each with what replaced it.
- [index.md](index.md) lists every way by its moment and question, and the ways within each; it is built from the
  docs, never written by hand.
- A project **cites** a way by its doc and heading (`ways/delegating.md`, *The brief*) and never copies it
  ([the-record.md](ways/the-record.md), *A project's own ways*).
- **Always-on** ways are those printed into every session at its start ([hooks/core.md](hooks/core.md)); the others are
  read when their moment comes.
- **A project's STATE** is its one file of what is decided, what runs and what waits
  ([the-record.md](ways/the-record.md), *A project's STATE*).
- **A harness** is a program that runs an agent; Claude Code is one.
- **A pin** is the release of the ways that a node's projects run, which the node's rules settle
  ([shared-nodes.md](ways/shared-nodes.md), *The pinned release and the projects on a node*).

## The tools

| Tool | What it does |
|---|---|
| [tools/prose-check/](tools/prose-check/README.md) | Checks writing against [writing.md](ways/writing.md); per commit |
| [tools/rewrap/](tools/rewrap/README.md) | Rewraps one Markdown list item or paragraph to 120 characters |
| [tools/costs/](tools/costs/README.md) | Measures what a session and its agents spend, and the week's costs |
| [tools/review-pages/](tools/review-pages/README.md) | Builds review pages and a desk from a project's `.md` docs |
| [tools/state-check/](tools/state-check/README.md) | Reports where a project's STATE has left its shape |
| [tools/cite-check/](tools/cite-check/README.md) | Finds citations of a way in a project's docs that do not resolve |
| [tools/message-time/](tools/message-time/README.md) | Gives the UTC time of a person's message, from the transcripts |
| `tools/plugin/build_plugin.py` | Builds the plugin's skills, its always-on core and `index.md` from the docs |
| `tools/plugin/check_ways.py` | Checks each way's shape and links; `bin/ways-index` checks a project's page |

Python is run through uv: `uv run --project <this repository's clone> python -X utf8 -I <tool>`.

## Install in full

What the three lines of *Install* leave out.

1. **The marketplace.** `claude plugin marketplace add` only makes the plugin known, as the marketplace
   `liminal-commons`. To fetch it through a clone's own git settings, clone it and add the clone's path instead.
2. **The project.** `claude plugin install` writes `"enabledPlugins": {"ways@liminal-commons": true}` into the
   project's `.claude/settings.json`. The plugin loads only in that project. Each person who works in the project adds
   the marketplace and installs the plugin once on their own machine.
3. **A new release.** `claude plugin marketplace update liminal-commons` (after a pull, where it was added from a
   clone), and in each project `claude plugin update ways@liminal-commons --scope project`. Claude Code installs a copy
   of the plugin for each version, so a pull alone reaches no session; a session started after the update loads the
   new version. Then the plugin's `bin/ways-cite-check docs` (or wherever the project's docs are) lists any citation of
   a way that no longer resolves ([tools/cite-check/](tools/cite-check/README.md)).

A session in a project that turns the plugin on gets the always-on ways at its start and a skill per doc
(`ways:<doc>`), each pointing to its doc. The plugin's version is the release's (`.claude-plugin/plugin.json`). Its
skills and core are built from the docs by `tools/plugin/build_plugin.py`; `--check` says whether they are up to date.

### On a shared machine (a node)

On a node whose rules make the shared ways a condition of hosting, the plugin is installed once for the account
instead (`--scope user`), and a frozen archive turns it off in its own `.claude/settings.local.json`
([ways/shared-nodes.md](ways/shared-nodes.md), *The pinned release and the projects on a node*). To take a new
release there, run the update once with `--scope user`. On a node that pins the ways, which release its projects run is
settled in the same place.

### An agent of another harness

The ways are Markdown; only the plugin's delivery is Claude Code's. An agent of another harness (Hermes, opencode)
takes them by pointing its standing instructions at two files of the ways' local clone, the same files, never a copy:
[hooks/core.md](hooks/core.md), the always-on ways, and [index.md](index.md), every way by its moment. It stamps a time
by the clock, and by `bin/ways-message-time` where it can read its transcript. Nothing else is built for other
harnesses until a project that takes the ways has an agent of one.

## About this repository

This repository only receives releases; it is never edited by hand. What changed in each release:
[CHANGELOG.md](CHANGELOG.md). It is free to use under the MIT licence ([LICENSE](LICENSE)). No support is promised;
ideas and corrections are welcome as issues ([CONTRIBUTING.md](CONTRIBUTING.md)). It is not related to
`aaronsb/agent-ways`, which also calls its guidance *ways*.
