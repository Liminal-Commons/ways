"""Claude Code's record, read: the one reader behind which `tools/message-time` and `tools/costs` read a session.

A harness keeps a record of each session. The two tools never open one themselves; they ask a reader for the same
few things, whatever the harness:
- where a project's sessions are: `project_folder`, `session_files`, `agent_files`;
- a session's records, in order, each with its time: `read_records` (the record's own shape stays inside the reader
  and the tools that need Claude Code's tool names, `process_times` in session_costs.py);
- the person's messages: `person_text`, `prompt_kind`;
- what the agent wrote the person: `assistant_text`;
- the model calls and what each used: `model_calls`, each `{"id", "t", "model", "input", "cache_write_5m",
  "cache_write_1h", "cache_read", "output", "web_searches"}`, once each.

A reader for another harness gives the same names with its own record read inside; none is written until that record's
format has been seen in a session's real record. Claude Code's is the one written now: a transcript is
`~/.claude/projects/<encoded folder>/<session>.jsonl`, its agents' are `<session>/subagents/agent-*.jsonl`, and each
line is a JSON record with a `timestamp`.

Standard library only.
"""

import datetime
import glob
import json
import os
import re

NAME = "Claude Code"
SKIPPED_STARTS = ("<system-reminder>", "<task-notification>", "<local-command", "<command-", "[SYSTEM NOTIFICATION")


def projects_root():
    """Where Claude Code keeps every project's transcripts, for the user this runs as."""
    return os.path.join(os.path.expanduser("~"), ".claude", "projects")


def encode(path, everything=False):
    """The folder name Claude Code gives a project's transcripts: ":", "\\" and "/" become "-".

    With everything, each character other than a letter, a digit or "-" becomes "-", which is what Claude Code does
    to a path holding a "." or a space.
    """
    if everything:
        return re.sub(r"[^A-Za-z0-9-]", "-", path)
    return re.sub(r"[:\\/]", "-", path)


def project_folder(project, root):
    """The transcripts folder of a project under root, found without regard to case; None when there is none.

    The folder as given is tried, and then its real path (a short Windows name, or a link, resolved).
    """
    wanted = set()
    for path in (project, os.path.realpath(project)):
        wanted.update((encode(path).lower(), encode(path, everything=True).lower()))
    if not os.path.isdir(root):
        return None
    for name in sorted(os.listdir(root)):
        if name.lower() in wanted and os.path.isdir(os.path.join(root, name)):
            return os.path.join(root, name)
    return None


def session_files(folder):
    """The session transcripts in a project's folder, oldest first by modified time."""
    return sorted(glob.glob(os.path.join(glob.escape(folder), "*.jsonl")), key=os.path.getmtime)


def agent_files(session_path):
    """The transcripts of the agents a session started, by name."""
    sub = os.path.join(os.path.splitext(session_path)[0], "subagents")
    return sorted(glob.glob(os.path.join(glob.escape(sub), "agent-*.jsonl")))


def utc(stamp):
    """A record's ISO timestamp as an aware UTC datetime, or None."""
    if not isinstance(stamp, str):
        return None
    try:
        moment = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=datetime.timezone.utc)
    return moment.astimezone(datetime.timezone.utc)


def read_records(path):
    """Every record of a transcript that has a time, in order; a line that is not JSON is skipped."""
    found = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if isinstance(record, dict) and record.get("timestamp"):
                found.append(record)
    return found


def time_of(record):
    return utc(record.get("timestamp"))


def prompt_kind(record):
    """Who wrote a prompt record: "human", "task-notification" or "peer"; None for a record that is not a prompt."""
    if record.get("type") != "user":
        return None
    origin = record.get("origin")
    if isinstance(origin, dict) and origin.get("kind") in ("human", "task-notification", "peer"):
        return origin["kind"]
    return None


def text_of(record):
    """A record's text, runs of white space as one space."""
    content = (record.get("message") or {}).get("content")
    if isinstance(content, list):
        content = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return " ".join((content or "").split())


def assistant_text(record):
    """What the agent wrote in a record (its text, not its tool calls); empty for a record that is not its own."""
    return text_of(record) if record.get("type") == "assistant" else ""


def person_text(record):
    """The text of a person's message in a record, or None when the record is not one."""
    if record.get("type") != "user" or record.get("isMeta") or record.get("isCompactSummary"):
        return None
    message = record.get("message")
    if not isinstance(message, dict):
        return None
    content = message.get("content")
    if isinstance(content, str):
        parts = [content]
    elif isinstance(content, list):
        parts = [p.get("text") for p in content if isinstance(p, dict) and p.get("type") == "text"]
    else:
        return None
    kept = [p for p in parts if isinstance(p, str) and not p.lstrip().startswith(SKIPPED_STARTS)]
    return "\n".join(kept) if kept else None


def model_calls(records):
    """Every model call among the records, once each (a response is written as several records), in order."""
    calls = {}
    for record in records:
        if record.get("type") != "assistant":
            continue
        message = record.get("message") or {}
        usage = message.get("usage")
        call_id = message.get("id") or record.get("requestId")
        model = message.get("model") or ""
        # A "<synthetic>" model is the harness's own notice, not a call.
        if not usage or not call_id or call_id in calls or not model.startswith("claude"):
            continue
        created = usage.get("cache_creation") or {}
        w5, w1 = created.get("ephemeral_5m_input_tokens"), created.get("ephemeral_1h_input_tokens")
        if w5 is None and w1 is None:
            w5, w1 = usage.get("cache_creation_input_tokens", 0) or 0, 0
        calls[call_id] = {
            "id": call_id, "t": time_of(record), "model": model,
            "input": usage.get("input_tokens", 0) or 0,
            "cache_write_5m": w5 or 0, "cache_write_1h": w1 or 0,
            "cache_read": usage.get("cache_read_input_tokens", 0) or 0,
            "output": usage.get("output_tokens", 0) or 0,
            "web_searches": (usage.get("server_tool_use") or {}).get("web_search_requests") or 0,
        }
    return list(calls.values())
