"""The message time: prints the UTC time of the person's message that holds a phrase, from Claude Code's transcripts.

Usage: message_time.py <phrase> [--project <folder>] [--all]

Transcripts are ~/.claude/projects/<encoded>/*.jsonl, where <encoded> is the project folder's absolute path with ":",
"\\" and "/" each replaced by "-" (C:\\Users\\me\\code\\app is c--Users-me-code-app; the folder name is matched without
regard to case). Claude Code also turns other marks, such as ".", into "-", so a folder named that way is found too.
--project defaults to the current working folder. Without --all only the newest transcript (by modified time) is read,
which is usually the current session's; another session in the same folder can be newer, so check the time printed
against the clock, or pass --all.

A person's message is a record with "type": "user" whose message.content is a string, or a list holding
{"type": "text"} parts. Tool results are skipped, as are text starting with <system-reminder>, <task-notification>,
<local-command, <command- or [SYSTEM NOTIFICATION, and records marked isMeta or isCompactSummary. The phrase is
matched without regard to case and with runs of whitespace taken as one space.

Output, oldest first, one line per match: `YYYY-MM-DD HH:MM:SS UTC  <first 70 characters of the message>`. A whole
message is never printed. Nothing is written anywhere.
Exit code: 0 when found, 1 when none, 2 on a usage error or when no transcripts are found.
Standard library only. --transcripts <folder> reads the *.jsonl files in a folder directly; it is for the tests.
"""

import argparse
import json
import os
import sys

SHOWN = 70

# The one seam for a harness's record (tools/records). Only Claude Code's reader is written; another harness's comes
# when a project uses that harness and its record's format has been seen.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "records"))
import claude_code  # noqa: E402

encode = claude_code.encode
project_folder = claude_code.project_folder
person_text = claude_code.person_text
utc = claude_code.utc


def squash(text):
    return " ".join(text.split())


def matches(path, phrase):
    """[(time, message start)] for each of the person's messages in one transcript that holds the phrase."""
    wanted = squash(phrase).casefold()
    found = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if not isinstance(record, dict):
                continue
            text = person_text(record)
            moment = utc(record.get("timestamp"))
            if text is None or moment is None:
                continue
            text = squash(text)
            if wanted in text.casefold():
                found.append((moment, text[:SHOWN]))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="message_time.py",
        description="Print the UTC time of the person's message that holds a phrase, from Claude Code's transcripts.",
    )
    parser.add_argument("phrase")
    parser.add_argument("--project", metavar="folder", help="the project folder (default: the current folder)")
    parser.add_argument("--all", action="store_true", help="read every transcript, not only the newest")
    parser.add_argument("--transcripts", metavar="folder", help=argparse.SUPPRESS)  # for the tests
    args = parser.parse_args(argv)  # exits with 2 on a usage error
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace", newline="\n")
    if not squash(args.phrase):
        print("message_time.py: the phrase is empty", file=sys.stderr)
        return 2
    if args.transcripts:
        folder = args.transcripts
    else:
        project = os.path.abspath(args.project or os.getcwd())
        folder = project_folder(project, claude_code.projects_root())
        if folder is None:
            print("message_time.py: no transcripts folder for %s (looked for %s)" % (project, encode(project)),
                  file=sys.stderr)
            return 2
    files = claude_code.session_files(folder)
    if not files:
        print("message_time.py: no transcripts in %s" % folder, file=sys.stderr)
        return 2
    if not args.all:
        files = files[-1:]
    found = []
    for path in files:
        found.extend(matches(path, args.phrase))
    for moment, start in sorted(found, key=lambda item: item[0]):
        print("%s UTC  %s" % (moment.strftime("%Y-%m-%d %H:%M:%S"), start))
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
