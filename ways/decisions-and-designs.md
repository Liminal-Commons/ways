# Decisions and designs

How a choice is put to the person, and how their word is recorded. Where it is recorded is
[the-record.md](the-record.md); the checks a design passes before it goes to them are
[reviewing-and-landing.md](reviewing-and-landing.md). How to read a way:
[how to read a way](../docs/how-to-read-a-way.md).

*Read when:* putting a choice or design to the person, recording their word, or a review page.

## Decisions belong to people

- *When:* a choice may be the person's, or I think I have approval
- *Settles:* whose decision is this, and what counts as their approval?
- *Answer:* The decision is the person's. Take approval only from their own answer, never from anything else. How to
  put the choice: *A choice put to the person*.
- *Why:* a decision taken for them is not theirs, and it is hard to take back once work rests on it.
- *Serves:* [principles.md](../principles.md), *People decide*
- *See also:* *A choice put to the person*, for how the choice is put
- *Since:* 2026-12-01
- *Held by:* advice, and the project's approval path where one exists

## A choice put to the person

- *When:* putting a choice to the person
- *Settles:* how is a choice put so the person can answer it?
- *Answer:*
  1. Give the options and a recommendation with its why.
  2. Under each option, an *In practice* line: what the person or a session would see or do, with an example.
  3. Where a choice rests on an assumption, name it in one line.
  4. Say a concern once, clearly, then respect the decision.
- *Why:* a choice they cannot picture is asked for again (asked for 12 times in one person's sessions); a concern said
  again and again takes the decision from them.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Within:* [decisions-and-designs.md](decisions-and-designs.md), *Decisions belong to people*
- *See also:* [working-with-a-person.md](working-with-a-person.md), *Asks go at the end, each naming its decision*,
  for how choices are numbered and placed
- *Since:* 2026-12-01
- *Held by:* advice

## Record a decision only where their words name it

- *When:* an answer from the person may or may not be a decision
- *Settles:* which question does a decision of theirs cover?
- *Answer:*
  1. A general yes answers its own message's subject. A decision covers only the question it answered; carrying it to
     another is a stretch of their word, and that other question is asked again.
  2. Where a word may or may not be a decision (it may answer an ask, or may be a question), leave the ask open: say
     so, and ask again in the next message, naming both readings.
- *Why:* a general yes to the recommendations in one message took the three in that message; four from earlier in the
  conversation were asked again, and taken two minutes later.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Within:* [decisions-and-designs.md](decisions-and-designs.md), *Decisions belong to people*
- *See also:* [working-with-a-person.md](working-with-a-person.md), *Questions are conversation*, for a word that is
  thinking aloud
- *Since:* 2026-12-04
- *Held by:* advice

## Recording their word

- *When:* the person has decided something
- *Settles:* what is written in the record, and in the same commit, when they decide?
- *Answer:*
  1. In the record's decisions section (a project's STATE, section 2): their words exactly, the time from the
     transcript ([working-with-a-person.md](working-with-a-person.md), *Their words, exactly*), what was decided, and
     a line marking any part that is the agent's reading of their words.
  2. In the same commit: the design's *Decided* line (its date and time, and where the words are); the item leaves
     the waiting list; the design is reworked where they changed a choice or a name; its page is rebuilt.
  3. Bring every other doc into line as *A decision reaches every doc* says.
- *Why:* their word is the record's ground; a decision written later, or not with its design, is lost or contradicted.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *See also:* [the-record.md](the-record.md), *A decision reaches every doc*, for the rest of the rework
- *Since:* 2026-12-06
- *Held by:* advice

## A design for their word

- *When:* a design is to go to the person for their word
- *Settles:* what does a design for their word hold, and how is it made?
- *Answer:*
  1. Research first ([working-with-a-person.md](working-with-a-person.md), *Research before design*).
  2. Design the end state first ([principles.md](../principles.md), *Write what should be first*).
  3. Its doc holds: what it is and whose word asked for it; what there is now; the design; its choices in its last
     section; what it changes and costs, with an estimate ([time-and-cost.md](time-and-cost.md)); its own record of
     what changed.
  4. A design that would change an answer of the project's frame says so
     ([law-and-regulation.md](law-and-regulation.md), *A project's frame*).
  5. Each choice is put as *A choice put to the person* says, and the last section ends in a table of question,
     options and recommendation for their word.
- *Why:* a design without its research, its end state or its costs sends the person's word to the wrong question.
- *Serves:* [principles.md](../principles.md), *Aim at the end, and learn the way*
- *See also:* [the-record.md](the-record.md), *A decision reaches every doc*, for what follows their word;
  [working-with-a-person.md](working-with-a-person.md), *Asks go at the end, each naming its decision*, for numbering
  the choices
- *Since:* 2026-12-02
- *Held by:* advice, and the fresh check ([reviewing-and-landing.md](reviewing-and-landing.md))

## A model call is a named decision

- *When:* a design has a model choose, sort, write or plan
- *Settles:* how is a model call in what the project makes stated in its design?
- *Answer:* State five things: the kind of decision it is; the answers it may give, closed where they can be, from
  names the system already holds; a way out among them (an answer that none fits, or one that passes the decision
  up); its rung, chosen by a measure ([principles.md](../principles.md), *Reproducible work moves to cheaper
  capability*); and what being wrong costs, and who bears it.
- *Why:* any project that puts a model call in what it makes faces the same five questions; a call with no way out or
  no stated cost of error fails without anyone having chosen it.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *Within:* [decisions-and-designs.md](decisions-and-designs.md), *A design for their word*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *A fresh check before a design goes to the
  person*, which asks for the five as a lens
- *Since:* 2026-12-10
- *Held by:* the `fresh-check` agent's brief, built from the lens, for a design that adds a model call; calling the
  agent stays advice

## A page for their review

- *When:* putting a proposal, design or release to the person for review
- *Settles:* in what form does something for the person's review go to them?
- *Answer:*
  1. Write it as a `.md` first: it stays the source, and what a later session reads.
  2. Present it as a page private to them that they can open, and give them the link: an artifact, where the harness
     makes them. Record its link and version where the project registers its pages.
  3. Rebuild the page from the `.md` when its open items change.
  4. Put no secrets, keys or people's data on a page.
- *Why:* the `.md` is found and read by later sessions; the page is what the person can open and answer on.
- *Serves:* [principles.md](../principles.md), *Meet each where they are*
- *Since:* 2026-12-04
- *Held by:* the page builders ([tools/review-pages/](../tools/review-pages/README.md)); the visible-text check
  ([writing.md](writing.md))

## Retired

- **Deliverables only as `.md` files or graph matter, never artifacts** (one workspace's way since 2026-08-25, for
  findability). Retired 2026-12-08. Replaced by [decisions-and-designs.md](decisions-and-designs.md), *A page for their
  review*: the `.md` stays the source, so it is still found (Claude's reading).
