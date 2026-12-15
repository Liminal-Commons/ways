# Costs

What an agent's session and the agents it starts spend, measured from the harness's record on this machine. The record
read now is Claude Code's (`~/.claude/projects/<folder>/<session>.jsonl`, and the agents' under
`<session>/subagents/`), through its reader, [records/claude_code.py](../records/claude_code.py). Another harness's
reader comes when a project uses that harness and its record's format is confirmed; none is written before. The
way they serve is [time-and-cost.md](../../ways/time-and-cost.md), *An estimate before, a ledger row after*.

## What each tool does

- `session_costs.py`: one session, and optionally one piece of work in it. Writes a JSON file with totals by day and
  by model, an episode for each message of the person (Claude's working time, its cost, the agents started, the time
  to the next message), each agent's time and cost, the compactions, and the time spent in processes by kind
  (checks, builds, git, waits and others). Given a from and a to time, it also sums the piece of work between them:
  its cost at API rates, working time, checks' minutes, agents, the person's messages and the words written to them.
  These are the figures of a ledger row.
- `week.py`: the last days (seven by default) in one paragraph for a project's STATE section 5, the Costs line: the
  project's cost at API prices, the account's other use on this machine, this allowance week's use as a share of the
  allowance, money paid at OpenRouter (when a key is given), the time in processes and the words written to the
  person.
- `refit_ledger.py <ledger.tsv>`: rewrites a ledger's header once, from `claude_working_min`, `his_messages` and
  `words_to_him` to `agent_working_min`, `person_messages` and `words_to_person`; its rows are unchanged. It refuses
  a file that is not a ledger and leaves one already refit as it is.
- `config.example.toml`: every setting, with its comment, the prices among them: a `[prices."<model>"]` table
  (`input`, `output`, `cache_read`, dollars per million tokens) for each model used.

Prices are the provider's list prices, set in the config. On a subscription they are not money paid; they measure the
share of the weekly allowance the work uses.

## Steps

1. Make the project's config: copy `config.example.toml` into the project (not into this repository), and set each
   value; the comments say what each is. Leave out `openrouter_key` if there is none; the output then says OpenRouter
   was skipped. A missing setting is named and the tool stops.
2. Run only through `uv run`, from the ways clone, never with a global Python. Write `<ways>` for the clone's path.
3. For one piece of work, find the session's transcript (the newest `.jsonl` in the project's folder under
   `~/.claude/projects/`) and give the piece's window in UTC:

       uv run --project <ways> python -X utf8 -I tools/costs/session_costs.py --config <config.toml> \
           <session.jsonl> <out.json> 2026-12-08T21:20:00Z 2026-12-08T21:55:00Z

   It prints the window's line (cost, agents, working minutes, checks' minutes, messages and words) and the
   session's. Leave out the two times to get the session alone. Write `<out.json>` outside the repository.
4. Take the ledger row's columns from the window's line and `<out.json>` (`window` holds each figure). The estimate
   made before the piece goes beside the actual.
5. For the week's paragraph, at each STATE update:

       uv run --project <ways> python -X utf8 -I tools/costs/week.py --config <config.toml> [days]

   It prints one paragraph beginning `**Costs (`; paste it into STATE section 5.
6. The allowance is a calibration: when the person gives a `/usage` reading, set `allowance_usd` from it (the example
   config says how) and note the reading's date in the project's STATE.

## Notes

- The folder's name is the project's path with separators and the colon turned into hyphens (`C:\work\app` becomes
  `c--work-app`); list `~/.claude/projects/` to see it.
- A new model needs its `[prices."<model>"]` table in the config; until then the tool stops, naming the model. It
  never prices one model as another.
- The JSON's keys are neutral too: `person_messages`, `words_to_person`, `agent_working_s` and the episode's
  `person_*` and `agent_*` keys.
- `week.py` reads the OpenRouter key's file and asks `openrouter.ai` for the key's own usage, which costs nothing.
  No other network call is made.
