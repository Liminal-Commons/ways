# On a shared machine (a node)

A *node* is a shared machine whose rules make the shared ways a condition of hosting a project
([ways/shared-nodes.md](../ways/shared-nodes.md)). Read your harness's page first
([claude-code.md](claude-code.md), [gemini-cli.md](gemini-cli.md), [antigravity.md](antigravity.md),
[grok-build.md](grok-build.md), [codex.md](codex.md), [opencode.md](opencode.md)); this page holds only what a node
changes.

## Install once for the account

Where a harness installs for a user and not only for a project, install the ways once for the account, so every
project on the node runs the same release. On Claude Code that is `--scope user`
([claude-code.md](claude-code.md)). A frozen archive the node's decider exempts by name turns the ways off in its own
local settings (on Claude Code, `.claude/settings.local.json`). Each project still turns the ways on in its own
committed settings, for its clones on other machines
([ways/shared-nodes.md](../ways/shared-nodes.md), *The pinned release and the projects on a node*).

To take a new release there, run the harness's update once for the account.

## The pin of a node

A pin is the release of the ways that the node's projects run; the node's rules settle which one.

- Where a harness has its own pin (Claude Code: the plugin's version, installed from a marketplace copy), the pin is
  that version.
- Where a harness has no pin of its own, **a pin is a tag of the ways' clone**: the node keeps one clone of
  `Liminal-Commons/ways`, the harness's package is installed from the clone's path, and taking a release is checking
  out the new tag in the clone. `ways 144` (2026-12-15) decided this; the rule is
  [ways/shared-nodes.md](../ways/shared-nodes.md), *The pinned release and the projects on a node*, point 5.
- A check lists each install on the node with the release it runs, and the clone's tag, against the pin
  ([tools/README.md](../tools/README.md), `tools/commons`).

## An agent of another harness on a node

An agent of a harness that has no package here takes the ways by pointing its standing instructions at two files of
the clone, the same files, never a copy: [hooks/core.md](../hooks/core.md), the always-on ways, and
[index.md](../index.md), every way by its moment.
