"""The prose check: checks writing against the style of ways/writing.md.

Usage: prose_check.py [--quotes] <file or folder>...
       prose_check.py --staged   (every rule, on the lines the staged commit adds)

Exit code: 0 when nothing is found, 1 when anything is found, 2 on a usage error.
Standard library only. Files are read as UTF-8 bytes, so a carriage return is seen.
"""

import argparse
import fnmatch
import html
import os
import datetime
import re
import subprocess
import sys

SKIP_DIRS = {".git", ".venv", "node_modules"}
FOLDER_SUFFIXES = (".md", ".html")
MAX_LINE = 120
IGNORE_FILE = ".prose-check-ignore"

# The future-stamp rule: a ~HH:MM stamp, read as UTC, from 1 to 60 minutes later than the clock.
STAMP = re.compile(r"~(\d{1,2}):(\d{2})(?!\d)")
WINDOW = 60
# A date beside a stamp gives it its day: an ISO date, or a day and a month in words, that ends at most BESIDE
# characters before the stamp, with no other stamp between. A stamp with none is read as today's.
MONTH_NAMES = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
               "november", "december")
_MONTH = "(" + "|".join(MONTH_NAMES) + ")"
DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})"
                  r"|(\d{1,2}) " + _MONTH + r"(?: (\d{4}))?"
                  r"|" + _MONTH + r" (\d{1,2})(?:,? (\d{4}))?", re.IGNORECASE)
BESIDE = 16
# A file a script makes says so in its first MADE_LINES lines; the times in it are its holder's, read there.
MADE = re.compile(r"\b(?:not|never)\s+(?:be\s+)?edit(?:ed)?\b(?:\s+\S+){0,3}?\s+by\s+hand\b|@generated|\bdo not edit\b",
                  re.IGNORECASE)
MADE_LINES = 10
COMMENT_MARK = re.compile(r"^\s*(?://+|#+|/?\*+|<!--|--|;+)\s*")

# Characters that are found wherever they stand, with the name used in the output.
MARKED = {
    chr(0x2014): "em-dash",
    chr(0x2013): "en-dash",
    chr(0x2018): "curly-quote",
    chr(0x2019): "curly-quote",
    chr(0x201C): "curly-quote",
    chr(0x201D): "curly-quote",
    "\r": "carriage-return",
    "\x0b": "vertical-tab",
}

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")

# Raw markdown left in a page's visible text. The emphasis pattern is the one vis.py used.
RAW_MARKDOWN = [
    (re.compile(r"\*\*"), "raw-markdown", 0),
    (re.compile(r"`"), "raw-markdown", 0),
    (re.compile(r"\]\("), "raw-markdown", 0),
    (re.compile(r"(?m)^[ \t]*(#{1,6} )"), "raw-markdown", 1),
    (re.compile(r"(?<![\w*])\*[A-Za-z][^*\n]{0,60}\*(?![\w*])"), "raw-markdown", 0),
]


def show(text):
    """Make text safe to print on one line: marked characters and controls are spelled out."""
    out = []
    for ch in text:
        if ch in MARKED and ch not in "\r\x0b":
            out.append("<U+%04X>" % ord(ch))
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\x0b":
            out.append("\\v")
        elif ch in "\n\t":
            out.append(" ")
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append("\\x%02x" % ord(ch))
        else:
            out.append(ch)
    return "".join(out)


def excerpt(line, index):
    return show(line[max(0, index - 20):index + 21])


def fence_state(line, state):
    """Track fenced code blocks. Returns (new state, whether this line is code).

    The state is None outside a fence, else (fence character, fence length). A fence line itself counts as code.
    """
    bare = line.rstrip("\r")
    found = FENCE.match(bare)
    if state is None:
        if found:
            return (found.group(1)[0], len(found.group(1))), True
        return None, False
    if found and found.group(1)[0] == state[0] and len(found.group(1)) >= state[1] and not found.group(2).strip():
        return None, True
    return state, True


def check_marked(lines, long_lines, tabs=False):
    """Marked characters and control characters in every line; lines over MAX_LINE outside fences when long_lines is
    true; a tab outside fences when tabs is true (Markdown). A control character is what a lost backslash leaves (a
    written `\\t` or `\\20` that reached Python as an escape): any below U+0020, or U+007F, but a tab, which code may
    hold."""
    found = []
    state = None
    for number, line in enumerate(lines, 1):
        state, in_code = fence_state(line, state)
        for index, ch in enumerate(line):
            if ch in MARKED:
                found.append((number, index + 1, MARKED[ch], excerpt(line, index)))
            elif ch == "\t":
                if tabs and not in_code:
                    found.append((number, index + 1, "tab", excerpt(line, index)))
            elif ord(ch) < 32 or ord(ch) == 127:
                found.append((number, index + 1, "control-char", excerpt(line, index)))
        length = len(line.rstrip("\r"))
        if long_lines and not in_code and length > MAX_LINE:
            found.append((number, MAX_LINE + 1, "long-line", "%d characters: %s..." % (length, show(line[:40]))))
    return found


def visible_text(source):
    """The visible text of a page, as vis.py took it: scripts and styles out, tags to line breaks, entities unescaped.

    HTML comments are taken out too, before the tags: vis.py did not, but a comment is not visible.
    """
    text = re.sub(r"(?s)<!--.*?-->", " ", source)
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", "\n", text)
    return html.unescape(text)


def position(text, offset):
    line = text.count("\n", 0, offset) + 1
    column = offset - (text.rfind("\n", 0, offset) + 1) + 1
    return line, column


def check_raw_markdown(text):
    found = []
    for pattern, kind, group in RAW_MARKDOWN:
        for match in pattern.finditer(text):
            offset = match.start(group)
            line, column = position(text, offset)
            found.append((line, column, kind, show(text[max(0, offset - 20):match.end() + 20])))
    return found


def list_quotes(lines):
    """Every span in straight double quotation marks, across line breaks, outside fenced code.

    Quotation marks are paired in order: the first with the second, the third with the fourth. A last one left
    over is listed as unpaired. Returns (line, column, kind, text) for each.
    """
    parts = []
    marks = []
    offset = 0
    state = None
    for number, line in enumerate(lines, 1):
        state, in_code = fence_state(line, state)
        if in_code:
            continue
        for index, ch in enumerate(line):
            if ch == '"':
                marks.append((offset + index, number, index + 1))
        parts.append(line + "\n")
        offset += len(line) + 1
    stream = "".join(parts)
    found = []
    for i in range(0, len(marks) - 1, 2):
        start, number, column = marks[i]
        end = marks[i + 1][0]
        found.append((number, column, "quote", '"%s"' % show(stream[start + 1:end])))
    if len(marks) % 2:
        start, number, column = marks[-1]
        found.append((number, column, "quote-unpaired", show(stream[start:start + 40])))
    return found


def check_file(path, quotes):
    """Returns (findings, listed quotes), each a list of (line, column, kind, text)."""
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        source = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise OSError("%s: not UTF-8 (%s)" % (path, error))
    suffix = os.path.splitext(path)[1].lower()
    listed = []
    if suffix == ".html":
        text = visible_text(source)
        findings = check_marked(text.split("\n"), long_lines=False) + check_raw_markdown(text)
    else:
        lines = source.split("\n")
        findings = check_marked(lines, long_lines=True, tabs=suffix == ".md")
        # Narrowest reading: quotes are listed for .md files only, not for other text files named.
        if quotes and suffix == ".md":
            listed = list_quotes(lines)
    return sorted(findings), sorted(listed)


def collect(paths):
    """The files to check. A folder gives every .md and .html file under it, in name order."""
    files = []
    for path in paths:
        if os.path.isdir(path):
            for folder, dirs, names in os.walk(path):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for name in sorted(names):
                    if name.lower().endswith(FOLDER_SUFFIXES):
                        files.append(os.path.join(folder, name))
        elif os.path.isfile(path):
            files.append(path)
        else:
            raise OSError("no such file or folder: %s" % path)
    return files


def future_stamps(line, now):
    """The ~HH:MM stamps in a line that are 1 to WINDOW minutes later than the clock.

    now is the clock, an aware datetime in UTC. A stamp with a date beside it (date_beside) is that day's, and the
    difference is counted from the clock to that day and time. A stamp without one is read as today's: the
    difference is counted forward from the clock, modulo a day, so a stamp more than WINDOW minutes ahead reads as an
    earlier day's and passes, and one past midnight (clock 23:50, stamp ~00:10) counts as 20 minutes ahead. Returns
    (column, stamp text, minutes ahead). Narrowest reading: every stamp is read as UTC whatever words follow it, and an
    hour over 23 or a minute over 59 is not a time and is left alone.
    """
    found = []
    stamps = list(STAMP.finditer(line))
    dates = list(DATE.finditer(line))
    clock = now.replace(second=0, microsecond=0)
    for index, match in enumerate(stamps):
        hour, minute = int(match.group(1)), int(match.group(2))
        if hour > 23 or minute > 59:
            continue
        day = date_beside(match, dates, stamps[index - 1].end() if index else 0, now)
        if day is None:
            ahead = (hour * 60 + minute - (clock.hour * 60 + clock.minute)) % 1440
        else:
            at = datetime.datetime(day.year, day.month, day.day, hour, minute, tzinfo=datetime.timezone.utc)
            ahead = int((at - clock).total_seconds() // 60)
        if 1 <= ahead <= WINDOW:
            found.append((match.start() + 1, match.group(0), ahead))
    return found


def date_beside(stamp, dates, after, now):
    """The day of the date that ends at most BESIDE characters before a stamp and starts after the stamp before it,
    or None. A date in words without a year is in the clock's year; a date that is no day of the calendar is None."""
    beside = [d for d in dates if after <= d.start() and d.end() <= stamp.start() <= d.end() + BESIDE]
    if not beside:
        return None
    g = beside[-1].groups()
    try:
        if g[0]:
            return datetime.date(int(g[0]), int(g[1]), int(g[2]))
        if g[3]:
            return datetime.date(int(g[5]) if g[5] else now.year, MONTH_NAMES.index(g[4].lower()) + 1, int(g[3]))
        return datetime.date(int(g[8]) if g[8] else now.year, MONTH_NAMES.index(g[6].lower()) + 1, int(g[7]))
    except ValueError:
        return None


def made_by_script(content):
    """Whether a file says, in its first MADE_LINES lines, that it is not edited by hand (a script makes it), its
    comment marks set aside."""
    head = " ".join(COMMENT_MARK.sub("", line) for line in content.split("\n")[:MADE_LINES])
    return bool(MADE.search(head))


def added_lines(diff):
    """The lines a unified=0 diff adds, as (path, new line number, text). Deleted files and binary files add none."""
    path = None
    number = 0
    added = []
    for row in diff.split("\n"):
        if row.startswith("+++ "):
            path = row[4:] if row[4:] != "/dev/null" else None
            if path and path.startswith("b/"):
                path = path[2:]
        elif row.startswith("@@"):
            match = re.match(r"@@ -\S+ \+(\d+)", row)
            number = int(match.group(1)) if match else 0
        elif row.startswith("+") and path:
            added.append((path, number, row[1:].rstrip("\r")))
            number += 1
    return added


def git_bytes(*args):
    """Run git and return its standard output; raises OSError, so that main exits with 2, when git fails."""
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True)
    if done.returncode != 0:
        raise OSError("git %s failed: %s" % (args[0], done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def ignored_globs(root):
    """The globs of .prose-check-ignore at the repository's root: one per line, # for a comment, none if no file."""
    path = os.path.join(root, IGNORE_FILE)
    if not os.path.isfile(path):
        return []
    with open(path, "rb") as handle:
        text = handle.read().decode("utf-8", "replace")
    globs = []
    for line in text.split("\n"):
        line = line.strip()
        if line and not line.startswith("#"):
            globs.append(line)
    return globs


def is_ignored(path, globs):
    """A glob with a slash is matched against the whole path (a * also crosses folders); one without, against the
    file's name in any folder."""
    for glob in globs:
        if "/" in glob.strip("/"):
            if fnmatch.fnmatchcase(path, glob.lstrip("/")):
                return True
        elif fnmatch.fnmatchcase(path.rsplit("/", 1)[-1], glob):
            return True
    return False


def check_added(path, content, numbers):
    """Every rule that applies to path, run on the staged content, kept to the lines in numbers.

    A .md file gets every rule, as a whole file does; another text file gets the dash, quote and control rules but not
    the line length or the tab. The context of a line (a fenced block) is read from the whole content.
    """
    lines = content.split("\n")
    markdown = os.path.splitext(path)[1].lower() == ".md"
    return [(number, column, kind, text) for number, column, kind, text in check_marked(lines, markdown, markdown)
            if number in numbers]


def check_staged(now):
    """Run every rule on the lines the staged commit adds. Returns findings as (path, line, column, kind, text)."""
    root = git_bytes("rev-parse", "--show-toplevel").decode("utf-8", "replace").strip()
    diff = git_bytes("diff", "--cached", "--unified=0", "--no-color", "--no-ext-diff", "--no-textconv",
                     "--ignore-submodules=all")
    globs = ignored_globs(root)
    by_path = {}
    for path, number, text in added_lines(diff.decode("utf-8", "replace")):
        by_path.setdefault(path, []).append((number, text))
    found = []
    for path in sorted(by_path):
        if is_ignored(path, globs):
            continue
        raw = git_bytes("show", ":" + path)
        try:
            if b"\x00" in raw:
                continue  # a binary file
            content = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue  # not text in UTF-8: none of the rules can be read from it
        numbers = {number for number, _ in by_path[path]}
        for number, column, kind, text in check_added(path, content, numbers):
            found.append((path, number, column, kind, text))
        if made_by_script(content):
            continue  # a made file's times are its holder's, read where they were written
        for number, text in by_path[path]:
            for column, stamp, ahead in future_stamps(text, now):
                found.append((path, number, column, "future-stamp",
                              "%s is %d minute%s later than the clock (%02d:%02d UTC)" % (
                                  stamp, ahead, "" if ahead == 1 else "s", now.hour, now.minute)))
    return sorted(found, key=lambda f: f[:3])


def clock(now=None):
    """The clock, an aware datetime in UTC. now stands in for it in the tests: HH:MM (today) or YYYY-MM-DDTHH:MM."""
    real = datetime.datetime.now(datetime.timezone.utc).replace(second=0, microsecond=0)
    if now is None:
        return real
    if "T" in now:
        return datetime.datetime.strptime(now, "%Y-%m-%dT%H:%M").replace(tzinfo=datetime.timezone.utc)
    hour, minute = now.split(":")
    return real.replace(hour=int(hour), minute=int(minute))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="prose_check.py",
        description="Check writing against the style of ways/writing.md.",
    )
    parser.add_argument("--quotes", action="store_true", help="also list every span in double quotation marks (.md)")
    parser.add_argument("--staged", action="store_true",
                        help="check every rule on the lines the staged commit adds")
    # For the tests only: stands in for the clock. Not in the design, kept out of the help.
    parser.add_argument("--now", metavar="[YYYY-MM-DDT]HH:MM", help=argparse.SUPPRESS)
    parser.add_argument("paths", nargs="*", metavar="file-or-folder")
    args = parser.parse_args(argv)  # exits with 2 on a usage error
    if bool(args.staged) == bool(args.paths):
        # Narrowest reading: --staged runs every rule on the staged lines and takes no paths.
        parser.error("give files or folders, or --staged alone")
    if args.now is not None and not re.fullmatch(r"(\d{4}-\d{2}-\d{2}T)?\d{1,2}:\d{2}", args.now):
        parser.error("--now takes HH:MM or YYYY-MM-DDTHH:MM")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8", newline="\n")
    if args.staged:
        try:
            staged = check_staged(clock(args.now))
        except OSError as error:
            print("prose_check.py: %s" % error, file=sys.stderr)
            return 2
        for path, line, column, kind, text in staged:
            print("%s:%d:%d: %s: %s" % (path, line, column, kind, text))
        print("prose-check: %d finding%s in the staged lines" % (len(staged), "" if len(staged) == 1 else "s"))
        return 1 if staged else 0
    try:
        files = collect(args.paths)
        results = [(path,) + check_file(path, args.quotes) for path in files]
    except OSError as error:
        print("prose_check.py: %s" % error, file=sys.stderr)
        return 2
    total = 0
    quotes_total = 0
    for path, findings, listed in results:
        for line, column, kind, text in sorted(findings + listed):
            print("%s:%d:%d: %s: %s" % (path, line, column, kind, text))
        total += len(findings)
        quotes_total += len(listed)
    summary = "prose-check: %d finding%s in %d file%s checked" % (
        total, "" if total == 1 else "s", len(files), "" if len(files) == 1 else "s")
    if args.quotes:
        summary += "; %d quote%s listed" % (quotes_total, "" if quotes_total == 1 else "s")
    print(summary)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
