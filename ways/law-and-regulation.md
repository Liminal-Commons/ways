# Law and regulation

How a session helps a project's founders make informed choices about the laws and regulations that may apply to what
they build. A project's *frame* is its short account of what it is, who makes it and where, whom it serves, and how it
reaches them. This doc covers the frame, the research, what each obligation becomes, choices and counsel, and keeping
it current. Which laws apply differs from project to project, and what a project finds is its own. Neither this doc
nor a session's research is legal advice. How to read a way: [how to read a way](../docs/how-to-read-a-way.md).

*Read when:* making what others use or holds their data, a design changing that, or a frame's review.

## A project's frame

- *When:* a project starts making what others use, or what holds their data
- *Settles:* does this project need a frame, and what does it hold?
- *Answer:*
  1. Propose a frame at the project's start, or when that first becomes true, for a project that makes a system others
     will use or that holds others' data. A project of docs or scripts names none, as it keeps no set.
  2. Answer six questions, each in a line or two, in the project's words, and confirm them with the person:
     what it is for and who uses it; its role (it makes the system, runs it for others, or uses someone else's);
     whose data it holds and of what kind (people's, sensitive, children's); where its makers and its legal entity
     are, and where its users and buyers are; whether it is sold or supplied commercially, by whom, and how large
     that party is; what it contains and promises (AI, cryptography, others' code and their licences, its published
     policies).
  3. Where the answers show no one else's data, nothing supplied commercially, and no AI or cryptography in what is
     supplied, say so and stop: no research follows until an answer changes. This stops the research; it never finds
     that no law applies, and the frame's reviews still come.
  4. Keep it in one doc of the project (for example `docs/frame.md`), a row in its table of facts and their holders
     ([the-record.md](the-record.md), *One holder for each fact*). It holds the six answers, the research's findings,
     and counsel's answers, each dated with whose it is.
  5. A design that would change an answer says so and updates the frame.
- *Why:* which laws apply differs from project to project, so the research needs the project's own account to start
  from, and a short form keeps a small project from a search it does not need.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *See also:* [decisions-and-designs.md](decisions-and-designs.md), *A design for their word*, for the design that
  updates the frame
- *Since:* 2026-12-08
- *Held by:* advice

## The research

- *When:* a frame needs its research, or a legal question comes up
- *Settles:* how is research into which laws may apply done and reported?
- *Answer:*
  1. Give a fresh agent the frame and not the session's view ([delegating.md](delegating.md)). It researches which
     frameworks may apply, and which it looked at and set aside, and why.
  2. It is research for the person's choice, never a finding that a law does or does not apply. Research a legal
     question to an answer for the person, not writing to an authority.
  3. Each claim cites a primary source (the law's own text, or its regulator's page) with the date it was read; a
     secondary source (a firm's or a vendor's page) is marked as one.
  4. Each finding names its jurisdiction. What was not found is said, and *nothing found* means only that the search
     found nothing.
  5. The report says it is not legal advice.
  6. Its fresh check fetches each cited source and confirms it says what is claimed
     ([reviewing-and-landing.md](reviewing-and-landing.md)).
- *Why:* a session's view leans toward what it already believes, and a claim with no source or date cannot be checked
  or kept current.
- *Serves:* [principles.md](../principles.md), *Claim only what was checked*
- *Since:* 2026-12-08
- *Held by:* advice

## What each obligation becomes

- *When:* the research names an obligation, or a law's duty is found
- *Settles:* where does each obligation live, so that the frame does not restate it?
- *Answer:* Give each obligation one holder, and have the frame cite it there.
  - A standing property of the system becomes an item of the project's set, with its check, marked *proposed* until
    the person's word, and with its *From a law* field
    ([invariants-and-possibilities.md](invariants-and-possibilities.md), *An item*). For example: a request to erase
    a person's data is answered within 30 days. The frame cites the item by number.
  - A published promise (a privacy policy, terms) is a standing property too: the system does what it says. It
    becomes an item of the set like any other, and its check compares the promise with what the system does.
  - A duty done once (an impact assessment before launch, say, or a notification before publishing) is work: it goes
    into section 5 of the project's STATE, *Next*, with when it is due ([the-record.md](the-record.md), *A project's
    STATE*), and the frame cites it.
- *Why:* a fact kept in two places goes stale in one, and a duty with no check or due date is forgotten.
- *Serves:* [principles.md](../principles.md), *Write it down, once*
- *See also:* [the-record.md](the-record.md), *One holder for each fact*, for the rule of one holder
- *Since:* 2026-12-08
- *Held by:* advice; each item's own check, where it has one

## Choices, and counsel

- *When:* a framework leaves room, or a finding needs a mark
- *Settles:* where the law leaves room or a finding needs a mark, who decides?
- *Answer:*
  1. Where a framework leaves room (which regions to serve, which data not to collect, whether to rely on an
     exemption), put it to the person with each option's cost. Say where the law closes an option: cost is not a
     defence where the law says so.
  2. Mark each finding, and propose the mark for the person to move either way: **the person's to decide**, with the
     costs shown; **counsel before launch**; or **counsel at a named point** (payments, a new region, a size). When
     in doubt, propose counsel.
  3. Never write that the project complies, is compliant, is exempt, or is not subject to a law, as your own
     conclusion.
  4. Record an exemption the person relies on in the frame as their choice, with what would end it.
- *Why:* the choice is the person's and the legal conclusion is counsel's; a session that states one as settled hides
  that it is neither.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Since:* 2026-12-08
- *Held by:* advice

## Keeping it current

- *When:* a design or event changes the frame, or its review is due
- *Settles:* when is a project's frame reviewed?
- *Answer:* Review the frame, and date each review in it:
  - when an answer changes (a new region, a new kind of data, a new use, a sale, a size passed);
  - on a date the research named (a duty that starts then);
  - before the system first reaches a new public;
  - once a year.
- *Why:* a frame goes stale as the project grows, and a duty can start on a date no one is watching.
- *Serves:* [principles.md](../principles.md), *Owed to all it reaches*
- *Since:* 2026-12-08
- *Held by:* advice

## Retired

None yet.
