# The ways in Codex

**4 met, 1 in part, all from the docs.**

## Install

The package is a plugin, `harnesses/codex/` of a clone of the ways repository: `.codex-plugin/plugin.json`, a hooks
config, `skills/`, `agents/` as TOML and `AGENTS.md`. Codex's docs say a plugin bundles skills, MCP and hooks; they do
not cover agents in a plugin, so the agents are copied by hand. The hooks find `bin/ways-hook` two folders up, so keep
the plugin in the clone. A harness may resolve a link to the package's folder instead of the clone, and then the hooks'
`../..` leaves the clone; this was not tried.

```text
git clone https://github.com/Liminal-Commons/ways <clone>
```

Copy `<clone>/harnesses/codex/agents/*.toml` into `~/.codex/agents` (or `.codex/agents`). Skills may go in
`~/.agents/skills`. By its docs, Codex asks once to trust the hooks (not tried). Needs `uv`.

## What you get

1. **The always-on core at the start: met.** The `SessionStart` hook prints the core as plain text. By its docs, hook
   output over about 2,500 tokens is saved to disk with a preview; the core is under that by an estimate, not a measure.
   The built `AGENTS.md` carries the same text, for use in place of the hook, not beside it (Codex has no import; its
   limit is 32 KiB in all, by its docs).
2. **The time with each message: met.** The `UserPromptSubmit` hook prints the time as plain text.
3. **The doc for each moment: met.** Skills in `~/.agents/skills`; links are followed, by its docs.
4. **The two agents: met.** One TOML file each, `name`, `description`, `developer_instructions`. No `model` is set, so
   Codex's own is used.
5. **A pinned release: in part.** No pin is documented, so the pin is the clone's tag.

## What differs

- Agents are TOML, and are built from the same text as the others.
- `${CLAUDE_PLUGIN_ROOT}` in the hooks is set by Codex for compatibility, by its docs.
- Codex is not installed on this machine (`ways 141` (b)).

## Take a release and pin

```text
git -C <clone> fetch --tags
git -C <clone> checkout <tag>
```

Copies of agents or `AGENTS.md` made by hand are not updated by this: copy again.

## Tried

Read from its docs, not tried. Codex is not installed here, so nothing of it was run.
