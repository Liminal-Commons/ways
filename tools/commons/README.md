# The rules builder

A command-line tool that builds a node's rules file (the `AGENTS.md` every agent on a shared machine reads) from the
ways' general rules and the node's own text, checks that the file is up to date, and deploys it. It uses only the
Python standard library. The design is `ways 76` (a): the file is built, pinned and deployed, and never edited by hand.
Run it through uv: `uv run --project product python -X utf8 -I product/tools/commons/build_rules.py <command> ...`.

## The source

A node's source is one Markdown file in the node's repository, laid out as its rules file will read. Everything in it
is the node's own and is copied as written, except an include line. An include stands alone on its line, or after a
list marker (`-`, `*`, `+`, `1.`):

- `{{way: <doc>.md | <heading>}}`: the way's heading in bold, then its *Answer*.
- `{{why: <doc>.md | <heading>}}`: its *Why*, labelled `*Why:*`.

`<doc>` is a file in the ways' `ways/` folder; `<heading>` is the text of a `## ` heading in it. The lines an include
brings are indented to the column the include's text starts at, so an include inside a numbered list stays inside its
item. Example:

```
## 4. Touch only yours

1. {{way: shared-nodes.md | Touch only yours}}
   On this node, Tailscale is never stopped.
   Why: {{why: shared-nodes.md | Touch only yours}}
```

Here the last line is refused: an include may not share its line with other text. Write it as two lines:

```
## 4. Touch only yours

1. {{way: shared-nodes.md | Touch only yours}}
   On this node, Tailscale is never stopped.
   {{why: shared-nodes.md | Touch only yours}}
```

That builds to the item, then the way's *Answer* under its bold heading, then the node's line, then the *Why*:

```
1. **Touch only yours**
   <the way's Answer, each line indented three spaces; a numbered Answer is a nested list>
   On this node, Tailscale is never stopped.
   *Why:* <the way's Why>
```

- An *Answer* or *Why* is the field's text up to the next field of the way, with two spaces of indent removed. The field
  may start on its own line or after its label.
- A doc or heading that is missing, a heading that its doc holds twice, and a way with no such field are refused.
- Trailing spaces are removed and the file ends with one newline.

## The pin

A file `ways.pin` at the root of the node's repository, with two lines:

```
tag: v1.2.0
commit: <the full 40-character commit the tag names>
```

The pin and the source are read from the node's last commit (`HEAD`), not the working folder, so what is built is what
the node's history holds. The docs are read from the ways clone at the pinned commit
(`git show <commit>:ways/<doc>.md`). The build refuses if the clone has no such tag, or the tag names another commit.
A new ways release changes nothing on a node until its decider moves the pin.

## The name test

At every build, an included *Answer* or *Why* may not name an operating system, a regime or a tool: Windows, Linux,
macOS, Ubuntu, Debian, Fedora, Docker, Podman, Kubernetes, WSL, Hyper-V, KVM, VMware, VirtualBox, PowerShell, uv, pip,
pipx, conda, npm, pnpm, winget, Homebrew, brew, systemd, launchd, Tailscale (list `FORBIDDEN_NAMES` in the tool). Whole
words, any case: so `windows` as an ordinary word is also found, and the way is rephrased. The node's own text may name
anything, and the heading of a way is not tested.

## The file

Its first line is a Markdown comment, so it is not read as a rule:

```
<!-- Built by build_rules.py from ways v1.2.0 (abc1234) and the node's def5678. Not to be edited: change the source,
then deploy. body sha256: <64 hex digits> -->
```

(on one line in the file). The hash is of the body, every line below the first, as UTF-8. Lines end with a line feed.

## The commands

| Command | What it does |
|---|---|
| `build --node <repo> --source <path in it> --ways <clone> --out <file>` | writes the file |
| `check <file> --node --source --ways [...]` | runs the tests below, then lists the releases in use; changes nothing |
| `deploy ...` | shows the change, and with `--yes` writes it (its flags below) |

`check` also takes `--max-bytes N`, `--max-lines N` and `--plugins <file>` (below).

`deploy` takes `--node`, `--source` and `--ways`, then `--target <file>`, `--log <file>`, `--who "<agent> (<owner>'s
session)"`, and the optional `--yes`, `--force`, `--backup-dir <folder>`, `--max-bytes N` and `--max-lines N`.

`check` runs three tests and says each failure on its own line:
1. The body no longer matches its hash: the file was edited by hand (or has no header from this tool). Exit 3.
2. A rebuild from the pin differs from the file: it is stale. Compared by body, so a new commit of the node that
   does not change the body is not stale. Exit 4.
3. The size: over `--max-bytes` (default 32768, the lowest cap any harness is known to apply, Codex's 32 KiB) or over
   `--max-lines` when given. Exit 5.

With more than one failure, the exit code is the first in that order.

### The listing: which release each project runs

After its tests, `check` lists the ways in use on the node, as in `ways 81` (the way *The pinned release and the
projects on a node*, in [shared-nodes.md](../../ways/shared-nodes.md)). It changes nothing, and apart from exit 8 it
does not change the exit code the three tests give (exit 8 comes last in the order):

- **The clone.** Its `HEAD` against the pinned commit. When they differ it says "a release not yet taken". That is
  expected between a release and the pin's move; read it as a fault only when it outlasts the release.
- **Each project.** Claude Code's record of installed plugins, `--plugins <file>` (default
  `~/.claude/plugins/installed_plugins.json`, the home folder of the user the tool runs as), holds for each project the
  commit its `ways` plugin is at. The listing gives each project's path and short commit, marked "at the pin" or
  "NOT at the pin". Paths are compared without regard to case or slash, so `c:\home\shop` and `C:/Home/Shop/` are
  one project, listed once with each commit it is recorded at. A plugin installed for the whole user is listed as
  "(user-wide install)". It does not judge whose project it is: a difference in another owner's project is theirs.
- **A pin that is a tag of the clone.** For a harness with no pin of its own (taking a release is checking out the
  new tag in the node's clone, `ways 144`), `--clone-tag <tag>` (repeatable) reads the commit that tag names in the
  ways' clone and marks it "at the pin" or "NOT at the pin". With `--clone-tag` and no `--plugins`, the plugin record
  is not read. The listing says which it read: "pin read from Claude Code's record of installed plugins" or "pin read
  from tags of the ways' clone". A tag the clone lacks fails with exit 9.
- **The shape expected.** An object with a `plugins` object; each key starting `ways@` holds a list of objects with a
  `gitCommitSha`, a `scope` and, for scope `project`, a `projectPath`. A record that is missing, not JSON or of another
  shape fails with exit 8 and says why, rather than passing.

Its limits: it reads what is installed, not what a running session loaded. A session started before an update runs
the old release until it starts again. A harness with no plugin is checked by `--clone-tag`. The
record is Claude Code's own file, not a promise of its format; if its format changes, the check fails loudly.

`deploy`, in order:
1. Refuses unless the node's repository has no uncommitted change to a tracked file (exit 6), and unless `--log` exists
   (it is appended to, never made). `--force` needs `--backup-dir`, and the folder must be outside the target's own
   folder (exit 2).
2. Builds, runs the name test and the size limits (exit 1 or 5), and prints the unified diff of the target against the
   new file.
3. Without `--yes` it stops there: a dry run, exit 0. It never prompts.
4. With `--yes`, refuses (exit 7) if the target was edited by hand since the last deploy: its body does not match its
   own hash, or it has no header from this tool (so the first deploy over a hand-kept file needs `--force`).
   `--force` first saves the edited file to `--backup-dir` as `<name>.<UTC time>.bak`, then goes on.
5. Writes the target, then appends one line to `--log`:
   `<UTC time to the minute>Z | <--who> | deployed <name> built from ways <tag> (<short commit>) and the node's <short
   commit>, body <short hash>, <lines> lines` and, if a backup was made, `, the edited file saved to <path>`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | done; for `deploy` without `--yes`, a dry run |
| 1 | a build refused: the pin, a missing doc, heading or field, a name in an included way, a bad include |
| 2 | a usage error or a missing input (a file, a repository, the log, a backup folder) |
| 3 | check: edited by hand |
| 4 | check: stale |
| 5 | check or deploy: over the size limit |
| 6 | deploy: the node's repository is not clean |
| 7 | deploy: the target was edited by hand and `--force` was not given |
| 8 | check: the record of installed plugins cannot be read or is not in the shape expected |
| 9 | check: a `--clone-tag` names no tag of the ways' clone |

## Tests

`uv run --project product python -X utf8 -I -m unittest discover -s product/tools/commons`. Each test makes its own git
repositories (a ways clone with a tag, a node with a pin and a source, a target and a log) in a temporary folder and
removes them. The record of installed plugins is a fixture file, never the real one. Nothing real is read or written.
The release check runs them.
