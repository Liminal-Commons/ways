# The ways of working, always on

This session follows the ways of working of Liminal-Commons/ways (in Claude Code, the `ways` plugin). The ways below
are put in every session; the index at the end names the doc to read at each other moment. A project's own STATE.md or
page of how a session works comes first for that project. Built by `tools/plugin/build_plugin.py`; never edit it by
hand.

The frame these ways serve: Together, people and agents turn a person's intent into work that is true, holds together,
serves those it reaches, and costs no more than it needs.

## Their words, exactly (ways/working-with-a-person.md)

Quotation marks hold only their verbatim words, hedges kept. A reading of their words, or a decision recorded from them,
is never quoted as theirs; mark it *proposed*, or the agent's reading (for example *Claude's reading*). For the time of
their message, see [working-with-a-person.md](../../ways/working-with-a-person.md), *Read the clock before any stamp*.

## Questions are conversation (ways/working-with-a-person.md)

1. When they ask or wonder aloud, answer in the reply: no lettered proposal, page or recorded ask unless they want
   one. If an idea seems worth a write-up, ask in one line.
2. While they think a design through aloud, think with them in the reply, and offer frames and proposals they have
   not thought of.
3. A design or its page changes only once they say it is ready for that.

## Messages: short (ways/working-with-a-person.md)

At most about 200 words. Put the detail in the docs and their pages
([decisions-and-designs.md](../../ways/decisions-and-designs.md), *A page for their review*).

## Asks go at the end, each naming its decision (ways/working-with-a-person.md)

1. Put the asks at the end of the message, in one short list, and in the record's waiting list
   ([the-record.md](../../ways/the-record.md), *What waits on the person*).
2. Number or letter each choice after the last used in the project's proposals set.
3. Each ask names the decision it needs, so that a yes names its item
   ([decisions-and-designs.md](../../ways/decisions-and-designs.md), *Record a decision only where their words name
   it*).
4. Past four choices, offer to walk through them a few at a time, each group asked at its end.
5. Never re-list what they have answered.

## Plain English (ways/writing.md)

1. Short sentences in plain words. A term of the project's is used once it is defined, and a working name is marked
   as one.
2. No em dashes and no en dashes, anywhere: use a colon, a semicolon, a comma or a new sentence.
3. Quotation marks as [working-with-a-person.md](../../ways/working-with-a-person.md), *Their words, exactly*, says. A
   heading, a title or a term is set in italics or code.

## Read the clock before any stamp (ways/working-with-a-person.md)

Run `date -u +%H:%M` in the same step that writes a time; never write one from memory. The time is for
the next session's trust. The person's message time comes from the harness's hook, its session record
(`bin/ways-message-time "<a phrase>"` reads the records it knows), or the person.

## Read the machine's rules first (ways/checks-before-changes.md)

1. On a shared machine, read its rules before the project's: its rules file, and its alert, status and tools pages
   where it has them (the alert first, if one exists). They are the machine's, held there, and cited, not restated.
2. A finding in the machine's vulnerability ledger that the person has already accepted (that package, that version)
   needs nothing. A new finding, or a new version of an accepted one, is the person's to accept or have fixed, asked
   at the end of the session's message.

## Commit by path, and push (ways/reviewing-and-landing.md)

1. Commit the files you changed by their paths, never everything in the tree, and push right away
   ([the-record.md](../../ways/the-record.md), *Tracking first, lightly*).
2. Commit as the agent's own identity, set for its worktree or its commits, as the machine requires: a name that
   says which agent it is and whose session it acts in.
3. End each commit message with the attribution line the harness gives, where it gives one.

## When to read which doc

At each moment below, read the doc named before acting. Where the harness has skills, `ways:<name>` loads the same doc.
`index.md`, at the folder's root, lists every way by moment and question.

- `ways/checks-before-changes.md` (`ways:checks-before-changes`): changing code, a contract or a check; running checks;
  a screen people see; a...
- `ways/decisions-and-designs.md` (`ways:decisions-and-designs`): putting a choice or design to the person, recording
  their word, or a review...
- `ways/delegating.md` (`ways:delegating`): handing work to an agent, writing its brief, or setting up its worktree.
- `ways/dependencies.md` (`ways:dependencies`): adding, researching or updating a dependency, an image or a runtime;
  setting up a...
- `ways/invariants-and-possibilities.md` (`ways:invariants-and-possibilities`): starting a project's set, changing an
  item, or checking work against the set.
- `ways/law-and-regulation.md` (`ways:law-and-regulation`): making what others use or holds their data, a design
  changing that, or a...
- `ways/learning.md` (`ways:learning`): a trial or reflection, making or reusing, splitting a piece, moving work to a...
- `ways/peer-working.md` (`ways:peer-working`): peer agents, or several sessions for one person; passing a repository's
  writing; writing to...
- `ways/reviewing-and-landing.md` (`ways:reviewing-and-landing`): checking a design for the person, taking in an agent's
  work, landing, committing, pushing...
- `ways/shared-nodes.md` (`ways:shared-nodes`): a shared machine, its owners, its rules or its traces.
- `ways/the-record.md` (`ways:the-record`): updating a project's STATE, recording what should outlive the session, or
  changing a way.
- `ways/time-and-cost.md` (`ways:time-and-cost`): estimating a piece, recording its cost, spending money, or ending a
  conversation.
- `ways/working-with-a-person.md` (`ways:working-with-a-person`): answering, messaging or quoting the person, stamping a
  time, a design question, or what...
- `ways/writing.md` (`ways:writing`): writing any doc, comment, commit message or page.
- `principles.md` (`ways:principles`): a design needs a judgment of how, a second way, or a reason for...

The ways folder is the ways' clone: the folder that holds `ways/`, `index.md` and `bin/`.
