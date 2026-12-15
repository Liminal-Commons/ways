# The harness's record, behind one seam

`tools/message-time` and `tools/costs` never open a harness's record themselves. They ask a reader, and the reader
gives the same few things whatever the harness: where a project's sessions are, a session's records with their times,
the person's messages, what the agent wrote to the person, and the model calls with what each used. The names are in
the docstring of [claude_code.py](claude_code.py).

## Which records are read

Claude Code's only: `~/.claude/projects/<folder>/<session>.jsonl` and the agents' `<session>/subagents/agent-*.jsonl`.
A reader for another harness is written when a project uses that harness and a session's real record has shown its
format; one written against a format not yet seen is a guess. Until then, a harness other than Claude Code has no
time or cost tool here, and its ledger row is made by hand.

One part still reads Claude Code's own tool names: `process_times` in `costs/session_costs.py` (which tool calls are
checks, builds or waits). A second reader moves it behind the seam, or gives its own.

## Tests

`uv run --project product python -X utf8 -I -m unittest discover -s product/tools/records`, on made-up records.
