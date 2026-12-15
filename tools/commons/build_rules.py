"""The rules builder: builds a node's rules file from the ways' general rules, checks it, and deploys it.

Usage: build_rules.py build  --node <repo> --source <path in it> --ways <clone> --out <file>
       build_rules.py check  <file> --node <repo> --source <path> --ways <clone> [--max-bytes N] [--max-lines N]
                             [--plugins <installed_plugins.json>] [--clone-tag <tag> ...]
       build_rules.py deploy --node <repo> --source <path> --ways <clone> --target <file> --log <file> --who <text>
                             [--yes] [--force --backup-dir <folder>] [--max-bytes N] [--max-lines N]

Exit codes: 0 done; 1 a build refused (pin, missing doc or heading, a name in an included way, a bad include);
2 usage error or a missing input; 3 check: the body no longer matches its hash (edited by hand); 4 check: a rebuild
from the pin differs (stale); 5 check or deploy: over the size limit; 6 deploy: the node's repository is not clean;
7 deploy: the target was edited by hand and --force was not given; 8 check: the record of installed plugins cannot
be read or is not in the shape expected; 9 check: a --clone-tag names no tag of the ways' clone.
A pin is read from one of two places, and the check says which: Claude Code's record of installed plugins (the
default), or, for a harness with no pin of its own, a tag of the ways' clone named by --clone-tag (repeatable): the
tag's commit is compared with the pin. With --clone-tag and no --plugins, the plugin record is not read.
Standard library only. The README holds the source format.
"""

import argparse
import datetime
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys

DEFAULT_MAX_BYTES = 32768
SHORT = 7
HEADER_START = "<!-- Built by build_rules.py"
HEADER = re.compile(r"^<!-- Built by build_rules\.py .* body sha256: ([0-9a-f]{64}) -->$")
INCLUDE = re.compile(
    r"^(?P<indent>[ \t]*)(?P<marker>(?:[-*+]|\d+[.)])[ \t]+)?"
    r"\{\{(?P<kind>way|why):\s*(?P<doc>[^|{}]+?)\s*\|\s*(?P<heading>[^{}]+?)\s*\}\}\s*$"
)
FIELD = re.compile(r"^- \*(?P<name>[^*]+):\*(?P<rest>.*)$")
PIN_LINE = re.compile(r"^(?P<key>tag|commit):\s*(?P<value>\S+)\s*$")

# Names an included Answer or Why may not hold: an operating system, a regime or a tool. Whole words, any case.
FORBIDDEN_NAMES = [
    "Windows", "Linux", "macOS", "Mac OS", "Ubuntu", "Debian", "Fedora", "Docker", "Podman", "Kubernetes", "WSL",
    "Hyper-V", "KVM", "VMware", "VirtualBox", "PowerShell", "uv", "pip", "pipx", "conda", "npm", "pnpm", "winget",
    "Homebrew", "brew", "systemd", "launchd", "Tailscale",
]
NAME_TEST = re.compile(
    r"(?<![\w-])(" + "|".join(re.escape(n).replace(r"\ ", r"\s+") for n in FORBIDDEN_NAMES) + r")(?![\w-])",
    re.IGNORECASE,
)


DEFAULT_PLUGINS = os.path.join("~", ".claude", "plugins", "installed_plugins.json")
PLUGIN_PREFIX = "ways@"


class Refusal(Exception):
    """A refusal with its message and exit code."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def git(repo, *args, check=True):
    """Run git in repo; returns stdout as text. A failure is a Refusal(1) naming the command."""
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if done.returncode != 0 and check:
        text = done.stderr.decode("utf-8", errors="replace").strip()
        raise Refusal(1, f"git {' '.join(args)} failed in {repo}: {text}")
    return done.stdout.decode("utf-8", errors="replace") if done.returncode == 0 else None


def require_repo(path, label):
    if not os.path.isdir(path):
        raise Refusal(2, f"{label} is not a folder: {path}")
    if git(path, "rev-parse", "--git-dir", check=False) is None:
        raise Refusal(2, f"{label} is not a git repository: {path}")


def read_pin(node):
    """The node's ways.pin, read from its HEAD: returns (tag, commit)."""
    text = git(node, "show", "HEAD:ways.pin", check=False)
    if text is None:
        raise Refusal(1, "the node's repository holds no committed ways.pin at its root")
    found = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = PIN_LINE.match(line)
        if not match:
            raise Refusal(1, f"ways.pin: cannot read the line: {line}")
        found[match["key"]] = match["value"]
    if set(found) != {"tag", "commit"}:
        raise Refusal(1, "ways.pin must hold one 'tag: <tag>' line and one 'commit: <full commit>' line")
    if not re.fullmatch(r"[0-9a-f]{40}", found["commit"]):
        raise Refusal(1, f"ways.pin: the commit must be the full 40-character hash, not: {found['commit']}")
    if found["tag"].startswith("-"):
        raise Refusal(1, f"ways.pin: not a tag name: {found['tag']}")
    return found["tag"], found["commit"]


def verify_pin(ways, tag, commit):
    """Refuse unless the tag names the commit in the ways clone."""
    named = git(ways, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}", check=False)
    if named is None:
        raise Refusal(1, f"the ways clone has no tag {tag}")
    if named.strip() != commit:
        raise Refusal(1, f"the tag {tag} names {named.strip()[:SHORT]}, not the pinned commit {commit[:SHORT]}")


def way_doc(ways, commit, doc, cache):
    if doc not in cache:
        text = git(ways, "show", f"{commit}:ways/{doc}", check=False)
        if text is None:
            raise Refusal(1, f"ways {commit[:SHORT]} has no doc ways/{doc}")
        cache[doc] = text.replace("\r\n", "\n").split("\n")
    return cache[doc]


def field_lines(doc, lines, heading, field):
    """The lines of a way's field (Answer or Why), dedented by two spaces, from the way under a '## ' heading."""
    starts = [i for i, line in enumerate(lines) if line.rstrip() == f"## {heading}"]
    if not starts:
        raise Refusal(1, f"{doc} has no heading: {heading}")
    if len(starts) > 1:
        raise Refusal(1, f"{doc} holds the heading twice, so the include is ambiguous: {heading}")
    body = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    for i, line in enumerate(body):
        match = FIELD.match(line)
        if not match or match["name"] != field:
            continue
        out = [match["rest"].strip()] if match["rest"].strip() else []
        for follow in body[i + 1:]:
            if follow.startswith("  ") or not follow.strip():
                out.append(follow[2:] if follow.startswith("  ") else "")
            else:
                break
        while out and not out[-1].strip():
            out.pop()
        if not out:
            raise Refusal(1, f"{doc}, {heading}: the {field} is empty")
        return out
    raise Refusal(1, f"{doc}, {heading}: no {field} field")


def name_test(doc, heading, field, lines):
    """Refuse when an included Answer or Why names an operating system, a regime or a tool."""
    for line in lines:
        found = NAME_TEST.search(line)
        if found:
            raise Refusal(
                1,
                f"name test: {doc}, {heading}: the {field} names '{found.group(1)}'; a general way names no "
                "operating system, regime or tool",
            )


def expand(source_text, ways, commit):
    """The body: the source with each include replaced by the way's lines."""
    cache = {}
    out = []
    for number, line in enumerate(source_text.replace("\r\n", "\n").split("\n"), 1):
        match = INCLUDE.match(line)
        if not match:
            if "{{way:" in line or "{{why:" in line:
                raise Refusal(1, f"source line {number}: an include must stand alone on its line: {line.strip()}")
            out.append(line.rstrip())
            continue
        doc, heading = match["doc"], match["heading"]
        field = "Answer" if match["kind"] == "way" else "Why"
        lines = field_lines(doc, way_doc(ways, commit, doc, cache), heading, field)
        name_test(doc, heading, field, lines)
        first = match["indent"] + (match["marker"] or "")
        rest = " " * len(first.expandtabs(4))
        if match["kind"] == "way":
            out.append(first + f"**{heading}**")
            out.extend((rest + text).rstrip() for text in lines)
        else:
            out.append(first + "*Why:* " + lines[0])
            out.extend((rest + text).rstrip() for text in lines[1:])
    while out and not out[-1]:
        out.pop()
    return "\n".join(out) + "\n"


def short_hash(body):
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def build_text(node, source, ways):
    """The whole file, built; also returns (tag, commit, node_commit, body)."""
    require_repo(node, "--node")
    require_repo(ways, "--ways")
    tag, commit = read_pin(node)
    verify_pin(ways, tag, commit)
    node_commit = git(node, "rev-parse", "HEAD").strip()
    source_text = git(node, "show", f"HEAD:{source}", check=False)
    if source_text is None:
        raise Refusal(1, f"the node's repository holds no committed source at: {source}")
    body = expand(source_text, ways, commit)
    header = (
        f"{HEADER_START} from ways {tag} ({commit[:SHORT]}) and the node's {node_commit[:SHORT]}. "
        f"Not to be edited: change the source, then deploy. body sha256: {short_hash(body)} -->"
    )
    return header + "\n" + body, (tag, commit, node_commit, body)


def split_file(text):
    """(header's hash or None, body) of a built file."""
    first, _, body = text.partition("\n")
    match = HEADER.match(first)
    return (match.group(1) if match else None), body


def read_file(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8")


def size_findings(text, max_bytes, max_lines):
    findings = []
    size = len(text.encode("utf-8"))
    if size > max_bytes:
        findings.append(f"size: {size} bytes is over the limit of {max_bytes}")
    lines = text.count("\n")
    if max_lines is not None and lines > max_lines:
        findings.append(f"size: {lines} lines is over the limit of {max_lines}")
    return findings


def write_bytes(path, text):
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


def cmd_build(args):
    text, _ = build_text(args.node, args.source, args.ways)
    write_bytes(args.out, text)
    print(f"built {args.out}: {text.count(chr(10))} lines")
    return 0


def cmd_check(args):
    if not os.path.isfile(args.file):
        raise Refusal(2, f"no such file: {args.file}")
    text = read_file(args.file)
    expected, body = split_file(text)
    fresh, (tag, commit, _, new_body) = build_text(args.node, args.source, args.ways)
    problems = []
    if expected is None:
        problems.append((3, "edited by hand: the file has no header from this tool"))
    elif short_hash(body) != expected:
        problems.append((3, "edited by hand: the body no longer matches the hash in its header"))
    if short_hash(new_body) != short_hash(body):
        problems.append((4, f"stale: a rebuild from ways {tag} ({commit[:SHORT]}) differs from the file"))
    for finding in size_findings(text, args.max_bytes, args.max_lines):
        problems.append((5, finding))
    print("the ways in use on this node (what is installed, not what a running session loaded):")
    print(clone_line(args.ways, tag, commit))
    if args.plugins is not None or not args.clone_tag:
        record = args.plugins or DEFAULT_PLUGINS
        print(f"pin read from Claude Code's record of installed plugins ({record}):")
        try:
            for line in plugin_listing(read_plugin_record(record), commit):
                print(line)
        except ValueError as error:
            problems.append((8, f"the record of installed plugins: {error}"))
    if args.clone_tag:
        print("pin read from tags of the ways' clone (for a harness with no pin of its own):")
        for name in args.clone_tag:
            try:
                print(clone_tag_line(args.ways, name, commit))
            except ValueError as error:
                problems.append((9, str(error)))
    for _, message in problems:
        print(f"check: {message}", file=sys.stderr)
    if problems:
        return problems[0][0]
    print(f"{args.file}: up to date, from ways {tag} ({commit[:SHORT]})")
    return 0


def same_path(path):
    """A path as compared: without regard to case or slash (the record spells one folder more than one way)."""
    return path.replace("\\", "/").rstrip("/").lower()


def read_plugin_record(path):
    """Each project's ways plugin from Claude Code's record of installed plugins: [(project path, commit)].

    Raises ValueError, saying why, when the file cannot be read or its shape is not the one expected: an object
    with a "plugins" object whose "ways@..." keys hold lists of objects with a "scope" and a "gitCommitSha", and a
    "projectPath" where the scope is "project".
    """
    try:
        with open(os.path.expanduser(path), "rb") as handle:
            record = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"cannot read {path}: {error}")
    plugins = record.get("plugins") if isinstance(record, dict) else None
    if not isinstance(plugins, dict):
        raise ValueError(f"{path}: no \"plugins\" object, so not the record's shape")
    found = []
    for key, entries in plugins.items():
        if not key.startswith(PLUGIN_PREFIX):
            continue
        if not isinstance(entries, list):
            raise ValueError(f"{path}: {key} is not a list")
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("gitCommitSha"), str):
                raise ValueError(f"{path}: an entry of {key} has no gitCommitSha")
            if entry.get("scope") == "project":
                if not isinstance(entry.get("projectPath"), str):
                    raise ValueError(f"{path}: a project entry of {key} has no projectPath")
                found.append((entry["projectPath"], entry["gitCommitSha"]))
            elif isinstance(entry.get("scope"), str):
                found.append((f"({entry['scope']}-wide install)", entry["gitCommitSha"]))
            else:
                raise ValueError(f"{path}: an entry of {key} has no scope")
    return found


def plugin_listing(found, commit):
    """Lines listing each project with the commit its ways plugin is at, marking those not at the pin."""
    projects = {}
    for path, sha in found:
        projects.setdefault(same_path(path), (path, []))[1].append(sha.lower())
    lines = []
    for key in sorted(projects):
        path, shas = projects[key]
        shown = ", ".join(dict.fromkeys(sha[:SHORT] for sha in shas))
        mark = "at the pin" if all(sha == commit for sha in shas) else "NOT at the pin"
        lines.append(f"  {path}: ways {shown}, {mark}")
    return lines or ["  no project takes the ways plugin"]


def clone_tag_line(ways, name, commit):
    """A line saying which commit a tag of the ways' clone names, and whether that is the pin. Raises ValueError when
    the clone has no such tag."""
    named = git(ways, "rev-parse", "--verify", "--quiet", f"refs/tags/{name}^{{commit}}", check=False)
    if named is None:
        raise ValueError(f"the ways clone has no tag {name}")
    named = named.strip()
    return f"  tag {name}: ways {named[:SHORT]}, {'at the pin' if named == commit else 'NOT at the pin'}"


def clone_line(ways, tag, commit):
    head = git(ways, "rev-parse", "HEAD").strip()
    if head == commit:
        return f"  the clone's HEAD {head[:SHORT]} is the pin"
    return f"  the clone's HEAD {head[:SHORT]} is not the pin {tag} ({commit[:SHORT]}): a release not yet taken"


def inside(path, folder):
    path, folder = os.path.realpath(path), os.path.realpath(folder)
    return os.path.commonpath([path, folder]) == folder


def cmd_deploy(args):
    if args.force and not args.backup_dir:
        raise Refusal(2, "--force needs --backup-dir, where the edited file is saved first")
    target_folder = os.path.dirname(os.path.abspath(args.target))
    if args.backup_dir and inside(args.backup_dir, target_folder):
        raise Refusal(
            2, f"--backup-dir must be outside the target's folder ({target_folder}), which holds only its own files"
        )
    if not os.path.isfile(args.log):
        raise Refusal(2, f"the log does not exist (it is appended to, never made): {args.log}")
    require_repo(args.node, "--node")
    if git(args.node, "status", "--porcelain", "--untracked-files=no").strip():
        raise Refusal(6, "the node's repository has uncommitted changes; commit them, then deploy")
    new_text, (tag, commit, node_commit, body) = build_text(args.node, args.source, args.ways)
    findings = size_findings(new_text, args.max_bytes, args.max_lines)
    if findings:
        for finding in findings:
            print(f"deploy: {finding}", file=sys.stderr)
        return 5
    old_text = read_file(args.target) if os.path.isfile(args.target) else ""
    diff = list(difflib.unified_diff(
        old_text.splitlines(keepends=True), new_text.splitlines(keepends=True),
        fromfile=f"{args.target} (now)", tofile=f"{args.target} (new)",
    ))
    sys.stdout.write("".join(diff) if diff else "no change to the target\n")
    if not args.yes:
        print("dry run: nothing written; run again with --yes to deploy")
        return 0
    backup = None
    if old_text:
        expected, old_body = split_file(old_text)
        if expected is None or short_hash(old_body) != expected:
            why = "has no header from this tool" if expected is None else "body no longer matches its header's hash"
            if not args.force:
                raise Refusal(7, f"the target was edited by hand ({why}); save it and use --force --backup-dir")
            os.makedirs(args.backup_dir, exist_ok=True)
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup = os.path.join(args.backup_dir, f"{os.path.basename(args.target)}.{stamp}.bak")
            write_bytes(backup, old_text)
    write_bytes(args.target, new_text)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    what = (
        f"deployed {os.path.basename(args.target)} built from ways {tag} ({commit[:SHORT]}) and the node's "
        f"{node_commit[:SHORT]}, body {short_hash(body)[:SHORT]}, {new_text.count(chr(10))} lines"
    )
    if backup:
        what += f", the edited file saved to {backup}"
    with open(args.log, "ab") as handle:
        handle.write(f"{now} | {args.who} | {what}\n".encode("utf-8"))
    print(f"deployed {args.target}")
    return 0


def parser():
    top = argparse.ArgumentParser(description="Build, check and deploy a node's rules file.")
    sub = top.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("--node", required=True, help="the node's git repository")
        p.add_argument("--source", required=True, help="the source file's path inside the node's repository")
        p.add_argument("--ways", required=True, help="a clone of the ways")

    def limits(p):
        p.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
        p.add_argument("--max-lines", type=int, default=None)

    build = sub.add_parser("build")
    common(build)
    build.add_argument("--out", required=True)
    check = sub.add_parser("check")
    check.add_argument("file")
    common(check)
    limits(check)
    check.add_argument("--plugins", default=None, help="Claude Code's record of installed plugins (default: "
                       "~/.claude/plugins/installed_plugins.json of the user this runs as, read unless a "
                       "--clone-tag is given)")
    check.add_argument("--clone-tag", action="append", default=[], metavar="TAG", help="a pin that is a tag of the "
                       "ways' clone, for a harness with no pin of its own; repeat for more than one")
    deploy = sub.add_parser("deploy")
    common(deploy)
    limits(deploy)
    deploy.add_argument("--target", required=True)
    deploy.add_argument("--log", required=True)
    deploy.add_argument("--who", required=True, help='"<agent> (<owner>\'s session)"')
    deploy.add_argument("--yes", action="store_true", help="write the target; without it, a dry run")
    deploy.add_argument("--force", action="store_true", help="overwrite a hand-edited target, saving it first")
    deploy.add_argument("--backup-dir")
    return top


def main(argv=None):
    try:
        args = parser().parse_args(argv)
    except SystemExit as stop:
        return 2 if stop.code else 0
    commands = {"build": cmd_build, "check": cmd_check, "deploy": cmd_deploy}
    try:
        return commands[args.command](args)
    except Refusal as refusal:
        print(f"{args.command}: refused: {refusal.message}", file=sys.stderr)
        return refusal.code


if __name__ == "__main__":
    sys.exit(main())
