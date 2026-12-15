# Time and cost

What the work spends, how it is tracked, and how it is managed. Decided 2026-12-08, from a measure of what one project's
sessions spent and what that gave (its working name: value for resources). How to read a way:
[how to read a way](../docs/how-to-read-a-way.md).

*Read when:* estimating a piece, recording its cost, spending money, or ending a conversation.

## What binds

- *When:* weighing what a piece is worth against what it costs
- *Settles:* what limits the work, so that I weigh value for resources against the right thing?
- *Answer:* Weigh value per unit of the person's attention and per share of the weekly allowance, and in money only
  where money is paid. Count tokens and tool calls, not the person's wall-clock time.
- *Why:* where money paid is small, what binds is the person's attention (the scarcest), the subscription's weekly
  allowance (when it runs out, the work stops until the week turns) and time to land; a project that pays real money
  weighs that too.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *See also:* [principles.md](../principles.md), *Reproducible work moves to cheaper capability*, for a procedure done
  twice becoming a tool
- *Since:* 2026-11-27
- *Held by:* advice; the week's paragraph measures it

## Money is asked first

- *When:* a task would spend money or a paid service
- *Settles:* is this spend allowed, and have I told the person what it costs?
- *Answer:* Ask first, saying what it costs, what it is for and what it should give. Wait for the yes. A check
  never calls a model.
- *Why:* money paid is the person's to decide; a spend taken without asking cannot be given back.
- *Serves:* [principles.md](../principles.md), *People decide*
- *Within:* [decisions-and-designs.md](decisions-and-designs.md), *Decisions belong to people*
- *Since:* 2026-11-24
- *Held by:* advice; a provider's own spending cap where one is set

## An estimate before, a ledger row after

- *When:* starting a piece, landing it, or updating STATE
- *Settles:* what do I record of a piece's cost, and when?
- *Answer:*
  1. Before a piece starts: its estimate (time, price at API rates, money paid), beside it in STATE section 5. It
     names each seam the piece crosses (another repository, a service, the data that steers the code) and says which
     it read at its source.
  2. When it lands: one row in the project's ledger (for example `results/costs/ledger.tsv`), measured from the
     session's transcript and its agents'
     (`tools/costs/session_costs.py <session.jsonl> <out.json> <from> <to>`). The checks' and other processes' run
     times count.
  3. Columns: `piece`, `from_utc`, `to_utc`, `rung`, `models`, `agent_working_min`, `checks_min`,
     `other_processes_min`, `agents`, `api_usd`, `paid_usd`, `person_messages`, `words_to_person`, `estimate`, `gave`.
  4. At each STATE update: the week's Costs paragraph in section 5, from `tools/costs/week.py`.
- *Why:* the estimate sits beside the actual, so estimates get better.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *See also:* [reviewing-and-landing.md](reviewing-and-landing.md), *A landing's record*, for the page and the row a
  landing leaves
- *Since:* 2026-12-08
- *Held by:* the tools ([tools/costs/](../tools/costs/README.md)); advice for the estimate

## API price is a share of the allowance

- *When:* reading a price at API rates on a subscription
- *Settles:* what does a price at API rates mean when no money is paid?
- *Answer:* On a subscription with no extra usage, read the price at API rates as the share of the weekly allowance the
  work uses, not as money paid. Calibrate the allowance from the person's reading of their usage (in Claude Code,
  `/usage`) at a known spend.
- *Why:* the allowance, not money, is what runs out.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *Within:* [time-and-cost.md](time-and-cost.md), *An estimate before, a ledger row after*
- *Since:* 2026-12-08
- *Held by:* `week.py`, which carries the calibration as a setting

## Where a conversation ends (a trial)

- *When:* a piece has landed and no agent of the session runs
- *Settles:* is this a good point to end the conversation and start a new one?
- *Answer:* Make STATE's *Resume here* true and pushed, and say in the session's message that this is a good point.
  The person starts a new conversation (in Claude Code, `/clear`) and says to resume.
- *Why:* in the first measure, re-reading a long conversation was over half a session's cost, and its summaries lose
  detail. A trial since 2026-12-08, evaluated by the ledger on 2026-12-15.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *Since:* 2026-12-08
- *Held by:* advice

## The words written to the person

- *When:* updating the week's Costs paragraph
- *Settles:* are the words written to the person counted?
- *Answer:* Count the words written to the person each week in the Costs paragraph. How long a message is:
  [working-with-a-person.md](working-with-a-person.md), *Messages: short*.
- *Why:* the person's attention is what binds, and words are what spend it.
- *Serves:* [principles.md](../principles.md), *Spend in proportion*
- *Within:* [time-and-cost.md](time-and-cost.md), *What binds*
- *Since:* 2026-12-08
- *Held by:* `week.py`

## Retired

None yet.
