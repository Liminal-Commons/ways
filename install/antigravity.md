# The ways in Antigravity

**2 met, 1 in part, 2 unknown.** Only what the docs state is counted.

## Install

The package is a plugin, `harnesses/antigravity/` of a clone of the ways repository: `plugin.json`, a hooks config,
`skills/` and `agents/`. Antigravity takes a plugin from a marketplace, a GitHub URL or a path; give it the path. The
hooks find `bin/ways-hook` two folders up, so keep the plugin in the clone. A harness may resolve a link to the
package's folder instead of the clone, and then the hooks' `../..` leaves the clone; this was not tried.

```text
git clone https://github.com/Liminal-Commons/ways <clone>
agy plugin install <clone>/harnesses/antigravity
```

The install line is read from `agy plugin --help` (`install <target>`, and the target must be a directory), not
tried. The docs read give no other line.

Then put the core where Antigravity reads standing instructions: the plugin's `AGENTS.md` is the core with its folder
named, to link or copy as the project's `AGENTS.md` (Antigravity also reads `~/.gemini/GEMINI.md`). Needs `uv`.

## What you get

1. **The always-on core at the start: unknown.** How a plugin delivers always-on text is not documented. The built
   `AGENTS.md` carries the core; whether Antigravity reads one from a plugin is not stated.
2. **The time with each message: met.** The `PreInvocation` hook fires before every model call, so `bin/ways-hook`
   prints the time once for each prompt, keeping the prompt's text in a temporary file. An identical prompt sent twice
   in a row is stamped once. A forum post says hooks failed in the IDE on Windows; that is not confirmed.
3. **The doc for each moment: met.** A plugin's `skills/`, one for each doc.
4. **The two agents: unknown.** Antigravity bundles agents in plugins; their file format and places are not documented.
   The package holds Markdown copies, and they may not load.
5. **A pinned release: in part.** No pin is documented, so the pin is the clone's tag.

## What differs

- The hook's exact schema is unconfirmed: the config follows Claude Code's shape, with the one event `PreInvocation`,
  and the output form is `injectSteps[].systemMessage`.
- The hook folder is named by `${CLAUDE_PLUGIN_ROOT}`, which Antigravity is said to honour for plugins imported from
  Claude Code; unconfirmed.
- `agy plugin import claude` migrates a Claude Code plugin; this package is not that.

## Take a release and pin

```text
git -C <clone> fetch --tags
git -C <clone> checkout <tag>
```

Copies of `AGENTS.md` are not updated by this: copy again, or link it.

## Tried

Read from its docs, not tried. Only `agy --version` (1.5.30) and `--help` were run here.
