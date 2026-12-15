# The ways in Claude Code

**5 of 5 met.** This is the harness the ways were built in; the plugin is the package.

## Install

On each machine once, and in each project that takes the ways:

```text
claude plugin marketplace add Liminal-Commons/ways
claude plugin install ways@liminal-commons --scope project
```

Commit the project's `.claude/settings.json`, and add one line to its `CLAUDE.md`: the general ways of working are
`Liminal-Commons/ways`, through the plugin `ways`; this file and the project's own docs hold only what is the project's.
Needs `uv` on the path of the shell that runs the hooks (Git Bash on Windows): the plugin's two hooks run
`bin/ways-hook` through it. Without `uv`, the start hook falls back to printing the core and the folder line, as
before the script, and the time with each message is not printed.

## What you get

1. **The always-on core at the start: met.** The `SessionStart` hook prints `hooks/core.md`, plain text.
2. **The time with each message: met.** The `UserPromptSubmit` hook prints the UTC time, plain text.
3. **The doc for each moment: met.** A skill for each doc, `ways:<name>`; the core's last section lists them.
4. **The two agents: met.** `fresh-check` and `piece`, in the plugin's `agents/`.
5. **A pinned release: met.** The plugin's version, from a marketplace copy that Claude Code keeps for each version.

## What differs

Nothing is missing. The other five pages are written against this one: where they differ, they say so.

## Take a release and pin

```text
claude plugin marketplace update liminal-commons
claude plugin update ways@liminal-commons --scope project
```

A session started after the update loads the new version. The pin is the plugin's `version` in
`.claude-plugin/plugin.json`. On a shared machine (`--scope user`) see
[ways/shared-nodes.md](../ways/shared-nodes.md), *The pinned release and the projects on a node*.

## Tried

The plugin is what runs every session of the ways' own work. The hooks now call `bin/ways-hook`; the script has been
run by hand and its tests pass, and it has not yet run from a Claude Code session since that change.
