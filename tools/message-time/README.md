# The message time

A small command-line tool that prints the UTC time of the person's message that holds a phrase, from the harness's
session record. The record read now is Claude Code's, through its reader
([records/claude_code.py](../records/claude_code.py)); another harness's reader comes when a project uses that harness
and its record's format is confirmed. It uses only the Python standard library, reads transcripts and never writes. A
way is recorded with the person's own words and the clock before any stamp
([working-with-a-person.md](../../ways/working-with-a-person.md)); this is how a session finds when a message was
sent, instead of guessing the time.

## What it reads

- Transcripts are `~/.claude/projects/<encoded>/*.jsonl`. `<encoded>` is the project folder's absolute path with `:`,
  `\` and `/` each replaced by `-`, so `E:\code\app` is `E--code-app`. The
  folder name is matched without regard to case. Claude Code also turns other marks (a `.` or a space) into `-`; a
  folder named that way is found too.
- `--project <folder>` names the project; it defaults to the current folder.
- Without `--all`, only the newest transcript (by modified time) is read, which is usually the current session's;
  another session in the same folder can be newer, so check the time printed against the clock. With `--all`, every
  transcript of the project is read.
- Each line of a transcript is a JSON record. A person's message is a record with `"type": "user"` whose
  `message.content` is a string, or a list holding `{"type": "text"}` parts. Tool results are not messages. Text that
  starts with `<system-reminder>`, `<task-notification>`, `<local-command`, `<command-` or `[SYSTEM NOTIFICATION` is
  left out, and so are records marked `isMeta` or `isCompactSummary`.
- The phrase is matched without regard to case, with each run of whitespace taken as one space.

## Output and exit code

One line per matching message, oldest first: `YYYY-MM-DD HH:MM:SS UTC  <first 70 characters of the message>`. A whole
message is never printed.

| Exit code | Meaning |
|---|---|
| 0 | at least one message holds the phrase |
| 1 | none does |
| 2 | usage error, an empty phrase, or no transcripts found for the project |

## How to run it

1. Work from the root of a clone of this repository (the folder holding `pyproject.toml`); python is run through uv
   only. In a session with the plugin enabled, `<the plugin's folder>/bin/ways-message-time <phrase>` does the same.
2. Give a phrase the person said, and read the exit code as it is, not through a pipe that hides it:

   ```
   uv run --project <ways clone> python -X utf8 -I tools/message-time/message_time.py "ways 42 through 51"
   ```

3. To search every session of the project, add `--all`; to search another project, add `--project <folder>`.
4. To run the tool's own tests, which use made-up transcripts in a temporary folder (the tool's `--transcripts`
   option, for tests only, reads the `.jsonl` files of a folder directly):

   ```
   uv run --project <ways clone> python -X utf8 -I -m unittest discover -s tools/message-time
   ```
