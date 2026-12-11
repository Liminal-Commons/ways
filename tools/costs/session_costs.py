"""What a Claude Code session and its agents spent: time, tokens and their price at API rates.

Reads one session's transcript (the .jsonl Claude Code keeps under ~/.claude/projects/<folder>/) and the
transcripts of the agents it started (<session>/subagents/agent-*.jsonl), and writes one JSON file:
- totals, by day (UTC) and by model;
- episodes: from each of the person's messages to their next, with Claude's working time in it, what it cost, the
  agents started in it, and how long their next message came after Claude's last word (their time, and time away);
- agents: each one's description, model, start, running time, tokens and price;
- compactions: when the context was summarised, and how large it was.

Prices are the Claude API's list prices per million tokens (the claude-api skill, cached 2026-11-03). On a Claude
subscription these prices measure what the work would cost on the API, and so how much of the subscription's
allowance it uses; they are not what is paid. Cache writes are priced by their
time to live (5 minutes: 1.25 times the input price; 1 hour: 2 times), cache reads at the model's read price.

Run, from the ways clone, with:
  uv run --project <ways clone> python -X utf8 -I tools/costs/session_costs.py --config <config.toml>
      <session.jsonl> <out.json> [from to]
(one command, on one line)
With from and to (ISO times, UTC), it also sums one piece of work: the session's calls between them and the agents
started between them.

The project's own settings are in its TOML config (see config.example.toml). This tool reads the [processes] table:
`checks` and `builds`, the patterns that say which commands are checks and which are builds. A setting that is
missing is named and the tool stops; there is no default.
"""

import argparse
import json
import re
import sys
import tomllib
from collections import defaultdict
from datetime import datetime
from pathlib import Path

class Config:
    """A project's TOML config. A setting that is asked for and missing is named, and the tool stops."""

    def __init__(self, path):
        self.path = Path(path)
        try:
            self.raw = tomllib.loads(self.path.read_text(encoding="utf-8"))
        except OSError as e:
            sys.exit(f"cannot read the config {self.path}: {e}")
        except tomllib.TOMLDecodeError as e:
            sys.exit(f"the config {self.path} is not valid TOML: {e}")

    def get(self, table, key, kinds, required=True):
        """The value of `key` in `[table]`, checked to be one of `kinds` (a type or a tuple of types). A missing
        required setting stops the tool; a missing optional one gives None."""
        v = (self.raw.get(table) or {}).get(key)
        if v is None:
            if not required:
                return None
            sys.exit(f"the config {self.path} has no setting [{table}] {key}: add it (config.example.toml says what "
                     f"it is)")
        kinds = kinds if isinstance(kinds, tuple) else (kinds,)
        if isinstance(v, bool) or not isinstance(v, kinds):
            names = " or ".join(k.__name__ for k in kinds)
            sys.exit(f"the config {self.path}: [{table}] {key} must be {names}, not {type(v).__name__}")
        return v

    def pattern(self, table, key):
        """A required setting that is a regular expression, compiled."""
        text = self.get(table, key, str)
        try:
            return re.compile(text)
        except re.error as e:
            sys.exit(f"the config {self.path}: [{table}] {key} is not a valid regular expression: {e}")


# Per million tokens: input, output, cache read. Cache writes follow from input (see above).
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-fable-5-2": (8.00, 40.00, 0.20),
}
WEB_SEARCH_PER_REQUEST = 0.01  # $10 per 1,000 searches
# A gap between two records longer than this is counted as waiting, not working.
IDLE_AFTER_S = 600


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def price(model, u):
    """The API price of one response's usage, and its token counts."""
    pin, pout, pread = PRICES.get(model, PRICES["claude-opus-5-5"])
    cc = u.get("cache_creation") or {}
    w5 = cc.get("ephemeral_5m_input_tokens")
    w1 = cc.get("ephemeral_1h_input_tokens")
    if w5 is None and w1 is None:
        w5, w1 = u.get("cache_creation_input_tokens", 0) or 0, 0
    w5, w1 = w5 or 0, w1 or 0
    inp = u.get("input_tokens", 0) or 0
    read = u.get("cache_read_input_tokens", 0) or 0
    out = u.get("output_tokens", 0) or 0
    web = ((u.get("server_tool_use") or {}).get("web_search_requests") or 0)
    cost = (inp * pin + w5 * pin * 1.25 + w1 * pin * 2 + read * pread + out * pout) / 1e6
    cost += web * WEB_SEARCH_PER_REQUEST
    return cost, {"input": inp, "cache_write": w5 + w1, "cache_read": read, "output": out}


def read_calls(path):
    """Every model call in a transcript, once each (a response is written as several records), and every record's
    time and kind, in order."""
    calls = {}
    records = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            t = r.get("timestamp")
            if not t:
                continue
            records.append(r)
            if r.get("type") == "assistant":
                m = r.get("message") or {}
                u = m.get("usage")
                mid = m.get("id") or r.get("requestId")
                if u and mid and mid not in calls and m.get("model", "").startswith("claude"):
                    cost, toks = price(m["model"], u)
                    calls[mid] = {"t": ts(t), "model": m["model"], "cost": cost, **toks}
    return list(calls.values()), records


def add(acc, c):
    acc["calls"] += 1
    acc["cost"] += c["cost"]
    for k in ("input", "cache_write", "cache_read", "output"):
        acc[k] += c[k]


def blank():
    return {"calls": 0, "cost": 0.0, "input": 0, "cache_write": 0, "cache_read": 0, "output": 0}


def working_seconds(times):
    """Time spent working among a run of record times: gaps up to IDLE_AFTER_S count, longer ones do not."""
    times = sorted(times)
    return sum(min((b - a).total_seconds(), IDLE_AFTER_S) for a, b in zip(times, times[1:])
               if (b - a).total_seconds() <= IDLE_AFTER_S)


def prompt_kind(r):
    if r.get("type") != "user":
        return None
    o = r.get("origin")
    if isinstance(o, dict) and o.get("kind") in ("human", "task-notification", "peer"):
        return o["kind"]
    return None


def text_of(r):
    c = (r.get("message") or {}).get("content")
    if isinstance(c, list):
        c = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return " ".join((c or "").split())


# What a process is, by its tool and command (the time tracked includes checks and other processes). Which commands
# are checks and which are builds is the project's: its config's [processes] checks and builds.
# A loop that only waits for something else (`until ...; do sleep`), or a Monitor, is a wait, not a process working.
WAITS = re.compile(r"^\s*(cd \S+\s*(;|&&)\s*)?(until|while)\b|\bsleep \d")
KINDS = ("checks", "builds and pages", "git", "other commands", "waits", "agents", "files and search", "web",
         "other tools")


def kind_of(name, inp, patterns):
    """The kind of a tool call; `patterns` is (checks, builds), the project's two compiled patterns."""
    checks, builds = patterns
    cmd = (inp or {}).get("command", "") if isinstance(inp, dict) else ""
    if name == "Monitor":
        return "waits"
    if name in ("Bash", "PowerShell"):
        if WAITS.search(cmd):
            return "waits"
        if checks.search(cmd):
            return "checks"
        if builds.search(cmd):
            return "builds and pages"
        if re.match(r"\s*(cd \S+\s*(;|&&)\s*)?git\b", cmd):
            return "git"
        return "other commands"
    if name == "Agent":
        return "agents"
    if name.startswith("mcp__claude-artifacts__publish") or name.startswith("mcp__claude-artifacts__edit"):
        return "builds and pages"
    if name in ("Read", "Edit", "Write", "Grep", "Glob", "NotebookEdit"):
        return "files and search"
    if name in ("WebSearch", "WebFetch"):
        return "web"
    return "other tools"


def process_times(records, patterns, w0=None, w1=None):
    """Each process's time, by kind, for the processes started in the window (all, without one):
    - run_s: from its start to its end: a tool call's result, or, for one run in the background (a command started
      there or moved there at its timeout, or an agent), the notice that it finished;
    - waited_s: the part Claude waited for, until the call's result.
    Parallel processes overlap, so the sums can exceed the time that passed. One with no notice yet counts the part
    Claude waited for."""
    uses = {}
    out = {k: {"count": 0, "run_s": 0.0, "waited_s": 0.0} for k in KINDS}
    for r in records:
        t = ts(r["timestamp"])
        if r.get("type") == "assistant":
            for b in (r.get("message") or {}).get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    inp = b.get("input") or {}
                    kind = kind_of(b.get("name", ""), inp, patterns)
                    bg = kind == "agents" or (isinstance(inp, dict) and bool(inp.get("run_in_background")))
                    uses[b["id"]] = [t, kind, bg, 0.0]
        else:
            c = (r.get("message") or {}).get("content")
            ends = []
            if r.get("type") == "user" and isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get("type") == "tool_result":
                        moved = "moved to the background" in json.dumps(b.get("content"))[:3000]
                        ends.append((b.get("tool_use_id"), "result", moved))
            # A background process's notice: in a session, a prompt of its own; in an agent, a queued command.
            att = r.get("attachment") if isinstance(r.get("attachment"), dict) else {}
            notice = (json.dumps(c) if prompt_kind(r) == "task-notification" else
                      str(att.get("prompt", "")) if att.get("type") == "queued_command" else "")
            if "<task-notification>" in notice:
                m = re.search(r"<tool-use-id>([^<]+)</tool-use-id>", notice)
                if m:
                    ends.append((m.group(1), "notice", False))
            for uid, how, moved in ends:
                if uid not in uses:
                    continue
                t0, kind, bg, _ = uses[uid]
                d = (t - t0).total_seconds()
                counted = w0 is None or (w0 <= t0 < w1)
                if how == "result":
                    if counted:
                        out[kind]["waited_s"] += d
                    if bg or moved:
                        uses[uid][2] = True  # it ends at its notice
                        uses[uid][3] = d if counted else 0.0
                        continue
                if counted:
                    out[kind]["count"] += 1
                    out[kind]["run_s"] += d
                del uses[uid]
    # A background process whose notice is not in the record (still running, or its notice lost): at least the part
    # Claude waited for.
    for t0, kind, bg, waited in uses.values():
        if waited:
            out[kind]["count"] += 1
            out[kind]["run_s"] += waited
    return out


def sum_processes(many):
    out = {k: {"count": 0, "run_s": 0.0, "waited_s": 0.0} for k in KINDS}
    for p in many:
        for k, v in p.items():
            for f in out[k]:
                out[k][f] += v[f]
    return out


def main(config, session_path, out_path, window=None):
    patterns = (config.pattern("processes", "checks"), config.pattern("processes", "builds"))
    session_path = Path(session_path)
    calls, records = read_calls(session_path)
    end = max(ts(r["timestamp"]) for r in records)

    # Agents: one transcript each, with its meta file.
    agents = []
    sub = session_path.with_suffix("") / "subagents"
    for p in sorted(sub.glob("agent-*.jsonl")):
        acalls, arecs = read_calls(p)
        if not arecs:
            continue
        meta = {}
        mp = p.with_suffix(".meta.json")
        if mp.exists():
            meta = json.loads(mp.read_text(encoding="utf-8"))
        acc = blank()
        for c in acalls:
            add(acc, c)
        times = [ts(r["timestamp"]) for r in arecs]
        agents.append({
            "id": p.stem.removeprefix("agent-"),
            "description": meta.get("description", ""),
            "model": sorted({c["model"] for c in acalls}),
            "start": min(times), "end": max(times),
            "running_s": (max(times) - min(times)).total_seconds(),
            "working_s": working_seconds(times),
            "processes": process_times(arecs, patterns),
            **acc,
        })

    # Episodes: from each of the person's messages to their next.
    prompts = [(ts(r["timestamp"]), text_of(r)) for r in records if prompt_kind(r) == "human"]
    episodes = []
    for i, (t0, text) in enumerate(prompts):
        t1 = prompts[i + 1][0] if i + 1 < len(prompts) else end
        ecalls = [c for c in calls if t0 <= c["t"] < t1]
        acc = blank()
        for c in ecalls:
            add(acc, c)
        rtimes = [ts(r["timestamp"]) for r in records if t0 <= ts(r["timestamp"]) < t1]
        eagents = [a for a in agents if t0 <= a["start"] < t1]
        # What Claude wrote to the person in the episode (its text, not its tool calls), and what they wrote: the
        # reading and writing their attention paid.
        said = sum(len(text_of(r).split()) for r in records
                   if r.get("type") == "assistant" and t0 <= ts(r["timestamp"]) < t1)
        last_claude = max((c["t"] for c in ecalls), default=t0)
        aacc = blank()
        for a in eagents:
            for k in aacc:
                aacc[k] += a[k]
        episodes.append({
            "from": t0, "to": t1, "his_words": text[:160], "his_word_count": len(text.split()),
            "claude_words_to_him": said,
            "claude_working_s": working_seconds(rtimes),
            "claude_last_word": last_claude,
            "his_next_after_s": (t1 - last_claude).total_seconds() if i + 1 < len(prompts) else None,
            "claude": acc, "agents": aacc, "agents_started": len(eagents),
            "cost": acc["cost"] + aacc["cost"],
        })

    # Totals, by day and by model.
    by_day = defaultdict(lambda: {"claude": blank(), "agents": blank()})
    by_model = defaultdict(blank)
    for c in calls:
        add(by_day[c["t"].date().isoformat()]["claude"], c)
        add(by_model[c["model"]], c)
    for p in sorted(sub.glob("agent-*.jsonl")):
        for c in read_calls(p)[0]:
            add(by_day[c["t"].date().isoformat()]["agents"], c)
            add(by_model[c["model"]], c)

    compactions = [{"t": r["timestamp"], "before_tokens": (r.get("compactMetadata") or {}).get("preTokens"),
                    "took_s": ((r.get("compactMetadata") or {}).get("durationMs") or 0) / 1000}
                   for r in records if r.get("type") == "system" and r.get("subtype") == "compact_boundary"]

    session = blank()
    for c in calls:
        add(session, c)
    agents_total = blank()
    for a in agents:
        for k in agents_total:
            agents_total[k] += a[k]
    out = {
        "session": session_path.stem, "from": min(ts(r["timestamp"]) for r in records), "to": end,
        "prices_per_million": PRICES, "idle_after_s": IDLE_AFTER_S,
        "claude": session, "agents_total": agents_total, "agent_count": len(agents),
        "claude_working_s": working_seconds([ts(r["timestamp"]) for r in records]),
        "by_day": by_day, "by_model": by_model, "episodes": episodes, "agents": agents,
        "compactions": compactions,
        "processes": {"claude": process_times(records, patterns),
                      "agents": sum_processes(a["processes"] for a in agents)},
    }
    if window:
        # One piece of work: the session's calls in the window and the agents started in it.
        w0, w1 = ts(window[0]), ts(window[1])
        piece = blank()
        for c in calls:
            if w0 <= c["t"] < w1:
                add(piece, c)
        pagents = [a for a in agents if w0 <= a["start"] < w1]
        for a in pagents:
            for k in piece:
                piece[k] += a[k]
        inw = [r for r in records if w0 <= ts(r["timestamp"]) < w1]
        rtimes = [ts(r["timestamp"]) for r in inw]
        his = sum(1 for r in inw if prompt_kind(r) == "human")
        said = sum(len(text_of(r).split()) for r in inw if r.get("type") == "assistant")
        procs = {"claude": process_times(records, patterns, w0, w1),
                 "agents": sum_processes(a["processes"] for a in pagents)}
        out["window"] = {"from": w0, "to": w1, "claude_working_s": working_seconds(rtimes),
                         "agents": len(pagents), "his_messages": his, "claude_words_to_him": said,
                         "processes": procs, **piece}
        checks = (procs["claude"]["checks"]["run_s"] + procs["agents"]["checks"]["run_s"]) / 60
        print(f"window: ${piece['cost']:.2f}, {len(pagents)} agents, Claude working "
              f"{working_seconds(rtimes) / 60:.0f} min, checks {checks:.0f} min, messages from the person {his}, "
              f"words to the person {said}")
    Path(out_path).write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(f"session ${session['cost']:.2f} in {session['calls']} calls; agents ${agents_total['cost']:.2f} "
          f"({len(agents)}); {len(episodes)} episodes; {len(compactions)} compactions")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="What a Claude Code session and its agents spent.")
    ap.add_argument("--config", required=True, help="the project's TOML config")
    ap.add_argument("session", help="the session's transcript, a .jsonl")
    ap.add_argument("out", help="the JSON file to write")
    ap.add_argument("window", nargs="*", help="from and to, ISO times in UTC (both or neither)")
    a = ap.parse_args()
    if len(a.window) not in (0, 2):
        ap.error("give both from and to, or neither")
    main(Config(a.config), a.session, a.out, a.window or None)
