# Ways

Ways of working for a person and the Claude sessions that work with them: how a session listens and answers, puts a
choice to the person and records their word, keeps the record, checks before it changes anything, delegates, reviews
and lands, spends, learns and writes. With them come the tools that hold them, and a Claude Code plugin that puts them
in front of each session. They are held apart from any one project, so that each project can use them and cite them.

This repository only receives releases; it is never edited by hand. What changed in each release:
[CHANGELOG.md](CHANGELOG.md). It is free to use under the MIT licence ([LICENSE](LICENSE)). No support is promised;
ideas and corrections are welcome as issues ([CONTRIBUTING.md](CONTRIBUTING.md)). It is not related to
`aaronsb/agent-ways`, which also calls its guidance "ways".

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

| Doc | What it holds |
|---|---|
| [working-with-a-person.md](ways/working-with-a-person.md) | How a session works with the person it serves |
| [decisions-and-designs.md](ways/decisions-and-designs.md) | Putting a choice to the person; recording their word |
| [the-record.md](ways/the-record.md) | One holder per fact; a project's STATE; how a way is kept and retired |
| [checks-before-changes.md](ways/checks-before-changes.md) | What is read and checked before a change |
| [shared-nodes.md](ways/shared-nodes.md) | A shared machine: its owners, rules and traces |
| [dependencies.md](ways/dependencies.md) | When to take a dependency, and keeping dependencies current |
| [delegating.md](ways/delegating.md) | Agents with briefs: when, where they work, the brief, the report |
| [reviewing-and-landing.md](ways/reviewing-and-landing.md) | Fresh checks and reviewers; landing work; committing |
| [time-and-cost.md](ways/time-and-cost.md) | Estimates, the cost ledger, money, where a conversation ends |
| [learning.md](ways/learning.md) | Trials, learning loops, the cost-capability ladder, reuse before you make |
| [writing.md](ways/writing.md) | How anything here, or written to the person, is written |
| [invariants-and-possibilities.md](ways/invariants-and-possibilities.md) | A project's invariants and possibilities |
| [law-and-regulation.md](ways/law-and-regulation.md) | Informed choices on the laws that may apply to a project |
| [principles.md](principles.md) | The general principles the ways cite |

## How to read a way

- **The person** is whoever the session serves. Where a way gives a number or a setting (about 200 words, Sonnet for
  agents), it is the setting of the person the ways were first written with; a project serving someone else may name
  theirs.
- **The machine** is the computer the session runs on. Where several people's agents share it, it has rules of its
  own (a rules file, and often an alert, a status page, a vulnerability ledger and a guard hook), which come before a
  project's.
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

## Using it in a project: the plugin

This repository is a Claude Code plugin, `ways`, and its own marketplace. A session in a project that turns it on gets
the always-on ways at its start (`hooks/core.md`) and a skill per doc (`ways:<doc>`), each pointing to its doc.

1. **On each machine, once:** `claude plugin marketplace add Liminal-Commons/ways`, which adds this repository as
   the marketplace `liminal-commons`. (To fetch it through a clone's own git settings, clone it and add the clone's
   path instead.) This only makes the plugin known.
2. **In the project:** `claude plugin install ways@liminal-commons --scope project`, which writes
   `"enabledPlugins": {"ways@liminal-commons": true}` into its `.claude/settings.json`; commit that file. The plugin
   loads only in that project. Each person who works in the project adds the marketplace and installs the plugin once
   on their own machine. On a node whose rules make the shared ways a condition of hosting, it is installed once for
   the account instead (`--scope user`), and a frozen archive turns it off in its own `.claude/settings.local.json`
   ([ways/shared-nodes.md](ways/shared-nodes.md), *The pinned release and the projects on a node*).
3. **In the project's CLAUDE.md, one line:** the general ways of working are `Liminal-Commons/ways`, through the plugin
   `ways`; this file and the project's own docs hold only what is the project's.
4. **To take a new release:** `claude plugin marketplace update liminal-commons` (after a pull, where it was added
   from a clone), and in each project `claude plugin update ways@liminal-commons --scope project`, or once with
   `--scope user` where it is installed for the account. Claude Code
   installs a copy of the plugin for each version, so a pull alone reaches no session; a session started after the
   update loads the new version. Then the plugin's `bin/ways-cite-check docs` (or wherever the
   project's docs are) lists any citation of a way that no longer resolves
   ([tools/cite-check/](tools/cite-check/README.md)).

On a node that pins the ways, which release its projects run is settled in [ways/shared-nodes.md](ways/shared-nodes.md),
*The pinned release and the projects on a node*.

The plugin's version is the release's (`.claude-plugin/plugin.json`). Its skills and core are built from the docs by
`tools/plugin/build_plugin.py`; `--check` says whether they are up to date.

### An agent of another harness

The ways are Markdown; only the plugin's delivery is Claude Code's. An agent of another harness (Hermes, opencode)
takes them by pointing its standing instructions at two files of the ways' local clone, the same files, never a copy:
[hooks/core.md](hooks/core.md), the always-on ways, and [index.md](index.md), every way by its moment. It stamps a time
by the clock, and by `bin/ways-message-time` where it can read its transcript. Nothing else is built for other
harnesses until a project that takes the ways has an agent of one.
