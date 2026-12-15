# Delegating to agents

When a session hands work to an agent, where the agent works, what its brief says, and what it reports. Taking its work
in is [reviewing-and-landing.md](reviewing-and-landing.md). How to read a way:
[how to read a way](../docs/how-to-read-a-way.md).

*Read when:* handing work to an agent, writing its brief, or setting up its worktree.

## When to hand work off

- *When:* work could go to an agent, or could stay with the session
- *Settles:* does this work go to an agent or stay with the session?
- *Answer:*
  - Hand it off when it is bounded, needs nothing from the conversation, and a check says when it is done (a linter,
    the suite, a done-check): code pieces, tests, sweeps across many files, inventories, mechanical fixes, research,
    fresh checks.
  - Use one agent for the work; an audit agent first only when the audit raises choices for the session or the person.
  - Keep with the session: design, anything the world meets, keys and secrets, and anything needing the conversation.
- *Why:* the session is not then distracted by work it need not do itself.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *Since:* 2026-12-03
- *Held by:* advice

## Which model

- *When:* choosing a model for an agent
- *Settles:* which model does an agent run on?
- *Answer:*
  - Agents run on the middle rung of the harness's models, not the smallest, for now: the person doubted the smallest
    could do much of this work (2026-12-08). With Claude, that is Sonnet, not Haiku.
  - Work moves to a cheaper model only by measurement.
  - A piece's rung is chosen by what being wrong costs, not by its size: which model builds it, and how strong a check
    it gets. A piece where being wrong costs people (their safety, their data, their money) gets a stronger model, or a
    second reviewer with that lens before it lands.
- *Why:* what binds is the reviewer's attention; a cheaper model is proved by the same check, not by expectation.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *See also:* [principles.md](../principles.md), *Reproducible work moves to cheaper capability*, which holds the
  rule for moving work down
- *Since:* 2026-12-08
- *Held by:* advice; each agent's model is in the cost ledger ([time-and-cost.md](time-and-cost.md)).

## Where an agent works

- *When:* setting up the place an agent will work
- *Settles:* where does an agent work, and how is its worktree set?
- *Answer:*
  1. Make a git worktree of the one working clone (no copy made for the occasion), on a branch of its own named for
     its piece, in the session's own scratch folder.
  2. The agent works only there; the main clone and its main branch are the session's.
  3. It commits on its branch and never pushes. The session reviews the diff, lands it and runs the checks.
  4. Remove the worktree once its work has landed (`git worktree remove`).
  5. Where it shares the clone's installed packages through a link (a `node_modules` junction, say), it never
     installs, and the link is removed first by a command that takes the link alone (on Windows, `cmd /c rmdir`).
- *Why:* a recursive delete follows the link and empties the clone's packages: on 2026-12-08 one clone's were found
  empty that way.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Since:* 2026-12-03
- *Held by:* advice; the brief.

## The brief

- *When:* writing the brief for an agent
- *Settles:* what does a brief hold, so the agent needs nothing from the conversation?
- *Answer:*
  1. **A brief holds the piece's own part:** where the work stands (what exists, what the decided designs say, which
     docs to read, read only; where the project keeps a set and the items the piece touches, by number
     ([invariants-and-possibilities.md](invariants-and-possibilities.md), *The set as a lens*); and that a design's
     *proposed*, or an agent's reading (such as *Claude's reading*), marks a detail that is not the person's word, built
     as written and named in the report); where it works (the worktree, its branch and the commit it starts from
     ([delegating.md](delegating.md), *Where an agent works*), its scratch folder, and the shared services it may use
     and how: a test database by its address, ports only from the project's reserved range); what to build; its checks;
     and what its report must say beyond the common.
  2. **The common rules come with the plugin's agent for a piece** (`agents/piece.md`, built from the list below): a
     session hands each piece to it, and the brief does not restate them. Where that agent cannot be used, as in another
     harness, the brief holds the list, citing this way.
  3. **The common rules:**
     - work only in your worktree and your scratch folder; never touch the main clone, its main branch or the record;
     - where the machine is shared, one test file at a time; start no other service, drop no database, and stop every
       process you start before you finish (the machine's rules);
     - keep to the piece the brief names, and build on what earlier pieces made, in their shapes; where a file is
       shared with other pieces, change only what the piece needs;
     - the contract is the one holder of every shape, changed with its examples and callers in one commit; checks
       change only where a decided design replaces what they assert, each change named with why
       ([checks-before-changes.md](checks-before-changes.md));
     - one right way ([principles.md](../principles.md), *One right way*, and *No compatibility layers*): where
       something seems to need a second way, stop short of it and say so;
     - names in the designs are working names; use them, and list every new name;
     - where the designs are silent, take the narrowest reading that keeps to them, say so in a code comment, and list
       it;
     - add no dependency; propose one in the report ([dependencies.md](dependencies.md));
     - the whole check passes before each commit ([checks-before-changes.md](checks-before-changes.md));
     - the writing style ([writing.md](writing.md)); small reviewable commits as the worktree's configured identity
       ([reviewing-and-landing.md](reviewing-and-landing.md), *Commit by path, and push*), never pushed
       ([delegating.md](delegating.md), *Where an agent works*);
     - the report: what it holds is [delegating.md](delegating.md), *The report an agent returns*.
- *Why:* an agent starts with none of the session's context; a brief that leaves a rule out gets work that must be
  redone, and rules restated in every brief drift apart and are left out by turns. Built once into the agent, they
  reach every piece, and each brief carries only what is its own.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *Since:* 2026-12-08
- *Held by:* the agent for a piece, for the common rules; the brief; the session's review of the report against it.

## The report an agent returns

- *When:* an agent finishes a piece and writes its final message
- *Settles:* what does an agent's final report hold?
- *Answer:* The report is the agent's final message. It holds:
  - the commit ids;
  - what was built and where, item by item against the brief;
  - every contract change and every new name;
  - each existing check changed, and why;
  - which checks pass and which fail, each failure read and said to wait on the piece or on something else;
  - every silent place and the reading taken, and anything stopped short of;
  - its reflection ([learning.md](learning.md), *Where a change lands: single, double and triple loop*);
  - that nothing is left running.
- *Why:* the session reviews the report against the brief, and takes in only what the report says is there.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Within:* [delegating.md](delegating.md), *The brief*
- *Since:* 2026-12-08
- *Held by:* the brief; the session's review of the report against it.

## Fresh agents for checks and reviews

- *When:* asking an agent to check or review work
- *Settles:* how does a check by an agent go, from what it is given to its findings?
- *Answer:*
  - Give it the files, never the session's conclusions.
  - Verify each finding against the sources before taking it in, since a check is sometimes wrong.
- *Why:* an agent given the conclusions is anchored on them. On 2026-12-06 two checks found 29 issues in a design's
  rework, one of them mistaken.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *A fresh check before a design goes to the person*,
  for a design
- *Since:* 2026-12-04
- *Held by:* advice

## Retired

None yet.
