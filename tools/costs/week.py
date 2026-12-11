"""The week's costs in one paragraph, for a project's STATE section 5 Costs line.

Sums the last days (seven by default, UTC) from the records Claude Code keeps on this machine:
- the project's sessions: every session in its transcript folder and the agents they started, at API prices
  (session_costs.py's prices), with the words Claude wrote the person;
- the account's other use on this machine: the sessions in the other folders the config lists, one total at API
  prices (it draws on the same subscription allowance);
- money paid: OpenRouter's spend this month and the key's limit, read from the key (it costs nothing); skipped when
  the config names no key.

Run, from the ways clone, with:
  uv run --project <ways clone> python -X utf8 -I tools/costs/week.py --config <config.toml> [days]

The project's own settings are in its TOML config (see config.example.toml). This tool reads the [processes] table
(as session_costs.py does) and the [week] table. A setting that is missing is named and the tool stops; only
openrouter_key is optional.
"""

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from session_costs import Config, price, process_times, sum_processes, text_of  # noqa: E402

PROJECTS = Path.home() / ".claude" / "projects"
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def transcripts(folder):
    for p in folder.glob("*.jsonl"):
        yield p, False
        sub = p.with_suffix("") / "subagents"
        for a in sub.glob("agent-*.jsonl"):
            yield a, True


def processes(folder, since, patterns):
    """The checks' runs and the other processes' times in the project's sessions and their agents since a time."""
    found = []
    for p, _ in transcripts(folder):
        records = []
        with open(p, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("timestamp", "") >= since:
                    records.append(r)
        found.append(process_times(records, patterns))
    return sum_processes(found)


def week(folder, since, words=False):
    """API price and calls since a time, and (for the project's own sessions) the words Claude wrote the person."""
    cost, calls, said = 0.0, 0, 0
    for p, is_agent in transcripts(folder):
        seen = set()
        with open(p, encoding="utf-8") as f:
            for line in f:
                if '"assistant"' not in line:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("type") != "assistant" or r.get("timestamp", "") < since:
                    continue
                if words and not is_agent:
                    said += len(text_of(r).split())
                m = r.get("message") or {}
                mid = m.get("id")
                if not mid or mid in seen or not m.get("usage") or not m.get("model", "").startswith("claude"):
                    continue
                seen.add(mid)
                cost += price(m["model"], m["usage"])[0]
                calls += 1
    return cost, calls, said


def openrouter(key_path):
    key = Path(key_path).read_text(encoding="utf-8").strip()
    req = urllib.request.Request("https://openrouter.ai/api/v1/key",
                                 headers={"Authorization": "Bearer " + key, "User-Agent": "ways-costs"})
    d = json.load(urllib.request.urlopen(req, timeout=20)).get("data", {})
    return d.get("usage_monthly") or 0, d.get("limit")


def folder_named(config, name):
    folder = PROJECTS / name
    if not folder.is_dir():
        sys.exit(f"the config {config.path} names the transcript folder {name}, and {folder} is not there")
    return folder


def main(config, days=7):
    patterns = (config.pattern("processes", "checks"), config.pattern("processes", "builds"))
    project = folder_named(config, config.get("week", "project_folder", str))
    others = config.get("week", "other_folders", list)
    for o in others:
        if not isinstance(o, str):
            sys.exit(f"the config {config.path}: [week] other_folders must be a list of folder names")
    others = [folder_named(config, o) for o in others]
    key_path = config.get("week", "openrouter_key", str, required=False)
    allowance = config.get("week", "allowance_usd", (int, float))
    weekday_name = config.get("week", "reset_weekday", str).lower()
    if weekday_name not in WEEKDAYS:
        sys.exit(f"the config {config.path}: [week] reset_weekday must be one of {', '.join(WEEKDAYS)}")
    reset_weekday = WEEKDAYS.index(weekday_name)
    reset_hour = config.get("week", "reset_hour_utc", int)
    if not 0 <= reset_hour <= 23:
        sys.exit(f"the config {config.path}: [week] reset_hour_utc must be from 0 to 23")

    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    mine, mycalls, said = week(project, since, words=True)
    procs = processes(project, since, patterns)
    checks_h = procs["checks"]["run_s"] / 3600
    others_h = sum(v["run_s"] for k, v in procs.items() if k not in ("checks", "agents", "waits")) / 3600
    other = sum(week(o, since)[0] for o in others)
    if key_path:
        paid, limit = openrouter(key_path)
        money = f"OpenRouter ${paid:.2f} (the key's limit ${limit} a month)"
    else:
        money = "not counted (the config names no openrouter_key, so OpenRouter was skipped)"
    # This allowance week: since the last reset.
    reset = now.replace(hour=reset_hour, minute=0, second=0, microsecond=0)
    reset -= timedelta(days=(now.weekday() - reset_weekday) % 7)
    if reset > now:
        reset -= timedelta(days=7)
    since_reset = reset.strftime("%Y-%m-%dT%H:%M:%S")
    used = week(project, since_reset)[0] + sum(week(o, since_reset)[0] for o in others)
    print(f"**Costs (`tools/costs/week.py`, {now:%Y-%m-%d ~%H:%M} UTC, the last {days} days):** the project's sessions "
          f"and their agents about ${mine:,.0f} at API prices ({mycalls:,} model calls), the account's other use on "
          f"this machine about ${other:,.0f}: a measure of the subscription's weekly allowance, not money paid. This "
          f"allowance week (since {reset:%a %Y-%m-%d %H:%M} UTC; it resets {weekday_name.capitalize()} "
          f"{reset_hour:02d}:00 UTC): about ${used:,.0f}, about {100 * used / allowance:.0f}% of the allowance of "
          f"${allowance:,.0f} at API prices that the config sets. Money paid this month: {money}. Time in the "
          f"project's sessions' processes: checks ran about {checks_h:.0f} hours ({procs['checks']['count']:,} runs), "
          f"the other processes about {others_h:.0f} hours (parallel runs overlap; loops that only wait apart). "
          f"Words Claude wrote the person: about {said:,}.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The week's costs in one paragraph.")
    ap.add_argument("--config", required=True, help="the project's TOML config")
    ap.add_argument("days", nargs="?", type=int, default=7, help="how many days back (default 7)")
    a = ap.parse_args()
    main(Config(a.config), a.days)
