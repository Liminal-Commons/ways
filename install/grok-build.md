# The ways in Grok Build (formerly Cursor)

**3 met, 1 in part, 1 not met.** Cursor's docs now answer with Grok Build's; the terminal agent is `cursor agent` or
`grok-build`.

## Install

The package is a plugin, `harnesses/grok-build/` of a clone of the ways repository: `.cursor-plugin/plugin.json`, a
hooks config (`version: 1`), `skills/`, `agents/` and `AGENTS.md`. Its plugins come from a git-based marketplace; the
install command for a path is not in the docs read, so see Grok Build's plugin reference. The hooks find `bin/ways-hook`
two folders up, so keep the plugin in the clone. A harness may resolve a link to the package's folder instead of the
clone, and then the hooks' `../..` leaves the clone; this was not tried.

```text
git clone https://github.com/Liminal-Commons/ways <clone>
```

Needs `uv`. Where the plugin cannot be taken from a path, the same parts go by hand: skills into `~/.agents/skills`,
agents into `~/.grok/agents` or `~/.cursor/agents`, and the core as `AGENTS.md`.

## What you get

1. **The always-on core at the start: met.** The `sessionStart` hook returns the core as `additional_context`. The
   built `AGENTS.md` carries the same text, for use in place of the hook, not beside it.
2. **The time with each message: not met.** By its docs, no hook of Grok Build's carries context on each prompt
   (`beforeSubmitPrompt` only blocks or shows a message), and the agent's own clock is not the message's time. The
   person gives the time, or the agent runs `date -u`.
3. **The doc for each moment: met.** Skills in `~/.agents/skills` or a plugin's `skills/`.
4. **The two agents: met.** `fresh-check` (read-only) and `piece`, Markdown, in `.grok/agents` or `.cursor/agents`.
5. **A pinned release: in part.** No pin is documented, so the pin is the clone's tag.

## What differs

- No `@` import: `@file` only asks the agent to read it. The core is inlined in `AGENTS.md` or sent by the hook.
- The folder variable `${CLAUDE_PLUGIN_ROOT}` in the hook is unconfirmed for Grok Build plugins.
- Not stated: whether links inside a skill work. The built skills give no relative path.
- The rename from Cursor is recent; the date was not found.

## Take a release and pin

```text
git -C <clone> fetch --tags
git -C <clone> checkout <tag>
```

Copies of skills, agents or `AGENTS.md` made by hand are not updated by this: copy again.

## Tried

Read from its docs, not tried. Only `cursor --version` and `--help` were run here (Cursor 3.34.8, usage `grok-build`).
