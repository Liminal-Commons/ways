# The record

Where each fact is kept, so that work survives a session's end and two places never disagree. How the person's word is
put and recorded is [decisions-and-designs.md](decisions-and-designs.md). How to read a way:
[how to read a way](../docs/how-to-read-a-way.md).

*Read when:* updating a project's STATE, recording what should outlive the session, or changing a way.

## One holder for each fact

- *When:* writing down a fact, or finding it written in two places
- *Settles:* where does each fact live, and how many times is it written?
- *Answer:*
  1. Write each fact in one place; everything else that shows it is built from that place or points to it.
  2. Name each concept once; point, don't copy.
  3. Keep a table of the project's facts and their one holder, in its page of how a session works
     ([the-record.md](the-record.md), *A project's page of how a session works*).
  4. Build a page, a desk (a page of what waits on the person, built from STATE) or a summary from the holder by a
     tool, never by hand beside it. A copy a tool makes has a check that fails when it differs from its holder, run
     with the project's checks.
  5. A decision is written once, in the project's STATE, section 2, and nowhere else restated.
- *Why:* a fact written twice drifts: on 2026-12-06 one project's desk, its STATE section 4 and its proposals set each
  held a stale copy of one ask; on 2026-12-14 a made copy of a project's set was 24 decided items behind its holder.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Since:* 2026-12-01
- *Held by:* the page builders, which build from the holder; the check of each made copy; advice for the rest.

## A decision reaches every doc

- *When:* a decision is made, or a piece lands touching a design
- *Settles:* after a decision or a landing, how do I bring every other doc into line?
- *Answer:*
  1. Check it against the designs in flight, and consolidate into fewer moves.
  2. List every place it touches: the designs, the record, the waiting list, the pages, the code (a fresh agent
     sweeping them, when more than a few).
  3. Rework each affected design whole against it, never line by line; do in the rework what can be done in it, not
     as side work ahead of it.
  4. Write the record in the same commit, as [decisions-and-designs.md](decisions-and-designs.md), *Recording their
     word*, says.
  5. A fresh check reads the reworked docs for places missed.
- *Why:* a surgical edit has missed places each time it was tried: a design left listing a choice as open after it
  was decided, seven facts of a legal draft stale after the designs they came from were replaced.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [the-record.md](the-record.md), *One holder for each fact*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *A fresh check before a design goes to the
  person*, for step 5
- *Since:* 2026-12-03
- *Held by:* advice

## Tracking first, lightly

- *When:* doing work whose state the record should show, or ending a piece
- *Settles:* when is the record brought up to date, and how much of it?
- *Answer:*
  1. Keep the record current as part of the work, not after it; commit and push it by path right away
     ([reviewing-and-landing.md](reviewing-and-landing.md), *Commit by path, and push*).
  2. Do not overdo it, but do it.
  3. Leave the work able to go on without you: its state is in the record, and what you learn is written where it
     belongs as you learn it.
- *Why:* a record kept after the work loses the thread and its coherence.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Since:* 2026-12-01
- *Held by:* advice

## A project's STATE

- *When:* updating a project's STATE, or starting one
- *Settles:* what shape does a project's STATE keep?
- *Answer:* One file, `STATE.md` (at the project's root, or in its docs), in this shape:
  - **Its opening, at most 20 lines:** read this first; **Last updated** (when, by whom, the latest changes in a line or
    two, newest first; older ones are dropped, since git holds them); **Resume here** (where a new conversation picks
    up, kept true at every landing: [time-and-cost.md](time-and-cost.md), *Where a conversation ends (a trial)*);
    **Keeping it true** (how STATE is kept current, in one paragraph).
  - **1. Aims:** what the person wants, in their words, or where their words are held.
  - **2. Decisions:** their words, dated, newest first; at most 400 lines.
  - **3. What runs:** only what runs now; a row is replaced, never given a line of what ran before.
  - **4. Waiting on them:** one item each ([the-record.md](the-record.md), *What waits on the person*).
  - **5. Next:** the path ahead, each piece's estimate, and the trials under way ([learning.md](learning.md),
    *Trials*); at most 120 lines.
  - Past a section's limit, its older part moves to a history file that STATE links. What happened is in git, never
    logged in STATE. A project without something that runs leaves out section 3 and keeps the numbers of the rest.
- *Why:* a fixed shape lets a new session find what it needs, and a limit keeps it short enough to be read. The state
  check ([tools/state-check/](../tools/state-check/README.md)) reports where a STATE has left this shape; it never
  rewrites.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [the-record.md](the-record.md), *One holder for each fact*
- *Since:* 2026-12-09
- *Held by:* advice; a project's desk and pages, where they are built from sections 2, 4 and 5
  ([tools/review-pages/](../tools/review-pages/README.md)); partly, the state check, which the desk's builder runs.

## What waits on the person

- *When:* the person asks what awaits them, or a design awaits their word
- *Settles:* where is what waits on the person kept, and how is it told?
- *Answer:*
  1. Keep each item in section 4 of STATE, one item each; it leaves when answered, and the answer goes to section 2.
  2. Keep the project's proposals in one organized set, each with its answer (*Since* 2026-12-02): a `proposals.md`, or
     a `proposals/` folder. A design's choices live in its doc, and the set points there; a design waiting in section 4
     has its entry in the set.
  3. When the person asks what awaits them, list section 4 in the reply: each item in a line, with the one thing they
     do (a word, a command, a click) and its page's link.
  4. Keep a desk only where the person uses it.
- *Why:* the person's attention is the scarcest thing; a waiting list kept in two places was found stale in one.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *Within:* [the-record.md](the-record.md), *A project's STATE*
- *Since:* 2026-12-09
- *Held by:* advice; the desk's builder, where a project keeps a desk.

## A hand-over to a new session

- *When:* the person's context may run out, or they change window or account
- *Settles:* what do I leave so a new session goes on without loss?
- *Answer:* Make the record true and pushed first (the resume line in STATE). Then write one message the person
  carries: where to work, what to read first, what is decided, what is open, the next step. It stands alone
  ([working-with-a-person.md](working-with-a-person.md), *A message for another's agent stands alone*).
- *Why:* asked for 6 times in one person's sessions; a long conversation's summary loses detail.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [time-and-cost.md](time-and-cost.md), *Where a conversation ends (a trial)*
- *Since:* 2026-12-10
- *Held by:* advice

## A way is kept in git, never only in a memory

- *When:* a standing instruction is given, or a lesson is learned
- *Settles:* where is a way, a decision or a lesson written?
- *Answer:* In the project's record or in the ways, in git. An agent's memory of a workspace, where its harness keeps
  one, holds only facts of one machine that no doc should hold; never a decision or a way. What an agent keeps is the
  served person's to see, correct and remove.
- *Why:* how the work is done changes as it goes, and a memory does not cross a session's boundary reliably.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Since:* 2026-11-30
- *Held by:* advice

## A project's page of how a session works

- *When:* a project's page of how a session works is needed or changes
- *Settles:* what does a project's page of how a session works hold?
- *Answer:*
  1. One page (for example `docs/how-a-session-works.md`) with: one line citing these ways for the general ways; its
     table of facts and their holders ([the-record.md](the-record.md), *One holder for each fact*); and **the way for
     each of its own kinds of change**, a table of *Change*, *The way now*, *Since* and *Interim?* (what the way now
     cannot yet hold, and what would hold it).
  2. It says which command is the way, not how to type it; commands live in the project's handbook.
  3. Beside them, a section of **the project's own ways** ([the-record.md](the-record.md), *A project's own ways*), and,
     for a project whose work others take, **who takes it** ([reviewing-and-landing.md](reviewing-and-landing.md), *When
     other projects take your work*).
  4. When it changes: [the-record.md](the-record.md), *Changing a way*.
- *Why:* a session needs one place to find the project's own ways and which holder keeps each fact.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [the-record.md](the-record.md), *One holder for each fact*
- *Since:* 2026-12-08
- *Held by:* advice

## A project's own ways

- *When:* a project wants its own rule, or one unlike a general way
- *Settles:* where is a project's rule written, and how does it relate to a general way?
- *Answer:*
  1. **Where:** in a section of its page of how a session works; its own principles in its own principles doc, if it
     has enough to need one. No second place.
  2. **Their shape:** the general ways' shape; the table of kinds of change stays for how each kind of change is made.
  3. **Three relations to a general way,** each said in the page. *Cites:* the project follows it as written; the page
     names it by doc and heading and holds nothing of it. *Narrows:* the project asks more, or chooses among what the
     way allows; the page names the way, and a narrowing needs only the project's own decision. *Adds:* a way where
     the general ways are silent.
  4. **Which wins:** a narrowing wins in that project. A way that would loosen or contradict a general way is held only
     at the person's word, recorded in the project's STATE, section 2, as an exception, and proposed the same day as a
     change to the general way.
  5. **Moving up:** when a second project would take a way, or the person says it is general, the session proposes it
     where the ways are developed; at their word it is written in general words and released, and the page then cites
     it in place of its own text, in the same change.
- *Why:* a narrowing still keeps the general way, so it wins; a loosening would leave two answers, so it is settled
  where the ways are developed.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [the-record.md](the-record.md), *A project's page of how a session works*
- *Since:* 2026-12-08
- *Held by:* advice

## Changing a way

- *When:* changing or retiring a way, or finding one wanting
- *Settles:* I am changing or retiring a way: what first, what else updates?
- *Answer:*
  1. Where the change shapes how we work, try it first ([learning.md](learning.md), *Trials*).
  2. The change is the person's word, recorded where the ways are developed. Each candidate names the principle it
     serves.
  3. Land the change, the doc it changes and a project's page of how a session works, if it is affected, in one commit;
     it reaches projects in a release ([CHANGELOG.md](../CHANGELOG.md)).
  4. A session in any project that finds a way wanting proposes the change as
     [the-record.md](the-record.md), *A project's own ways* says.
  5. The release signal: a miss of a way held only by advice asks whether a check, a tool or a hook could hold it, and
     the answer goes to the person. A way held by advice whose misses recur (missed again after it was written, in any
     project) moves down, to a tool, a check or a hook, or is written again. The session that sees it recur proposes
     which, naming each miss and where it is recorded; the way's *Held by* then names what holds it. A way that no
     longer fits at all is retired ([the-record.md](the-record.md), *Retiring a way*).
  6. A task a way asks, that a tool can do, becomes a tool: the way's *Held by* names it, and the tool is refined as it
     is used.
- *Why:* a change made apart from its doc and page leaves two answers; a miss that recurs shows advice is not enough.
- *Serves:* [principles.md](../principles.md), *Aim at the end, and learn the way*
- *Since:* 2026-12-08
- *Held by:* advice

## Retiring a way

- *When:* a way no longer fits, or has been replaced
- *Settles:* what is left of a way that is retired?
- *Answer:*
  1. Move the way to its doc's *Retired* section with its date and the way that replaced it, so a session that
     remembers the old way finds why it is gone.
  2. Remove code that only knew the old way once nothing is past it; never keep it just in case
     ([principles.md](../principles.md), *No compatibility layers*).
- *Why:* an old way left in the loaded set is followed, and one with no successor leaves a session with no answer.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *Within:* [the-record.md](the-record.md), *Changing a way*
- *Since:* 2026-12-08
- *Held by:* advice

## Retired

- **How a doc here is kept**. Retired 2026-12-10, renamed. Replaced by [the-record.md](the-record.md), *Changing a
  way*.
