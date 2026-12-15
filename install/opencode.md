# The ways in opencode

**3 met, 1 in part, 1 unknown.**

## Install

The package is `harnesses/opencode/` of a clone of the ways repository: a plugin file, `skills/`, `agents/` and
`AGENTS.md`. opencode has no command hook, only a plugin written in code, and no import, only an `instructions` key.

```text
git clone https://github.com/Liminal-Commons/ways <clone>
```

In `opencode.jsonc` (user or project):

```jsonc
{
  "instructions": ["<clone>/harnesses/opencode/AGENTS.md"],
  "plugin": ["<clone>/harnesses/opencode/plugins/ways.js"]
}
```

Skills go in `~/.agents/skills` (link or copy `<clone>/harnesses/opencode/skills/*`), agents in
`~/.config/opencode/agents/` (copy `agents/*.md`). Needs `uv`: the plugin runs `bin/ways-hook` through it.

## What you get

1. **The always-on core at the start: met.** The `instructions` key loads the built `AGENTS.md`: the core, with its
   folder named.
2. **The time with each message: unknown.** The plugin adds the time to the system prompt before each model call,
   through the hook named `experimental.chat.system.transform`. The docs read describe a newer plugin system
   (`ctx.session.hook`); which one opencode 1.19.6 has is untested, so the plugin may not load.
3. **The doc for each moment: met.** Skills in `~/.agents/skills`; paths in a skill are relative to its folder, by its
   docs.
4. **The two agents: met.** Markdown with `description` and `mode: subagent`; no `model` is set.
5. **A pinned release: in part.** opencode pins an npm package by version, but publishing there is out of scope, so the
   plugin is local and the pin is the clone's tag.

## What differs

- The time is added by plugin code, not by a command hook.
- The plugin finds `bin/ways-hook` three folders up from itself, so it must be used in the clone. A harness may resolve
  a link to the package's folder instead of the clone, and then the hooks' `../..` leaves the clone; this was not tried.

## Take a release and pin

```text
git -C <clone> fetch --tags
git -C <clone> checkout <tag>
```

Copies of skills or agents made by hand are not updated by this: copy again.

## Tried

Read from its docs, not tried. Only `opencode --version` (1.19.6) and `--help` were run here.
