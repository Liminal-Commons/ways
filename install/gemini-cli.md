# The ways in Gemini CLI

**4 of 5 met, 1 in part.** Gemini CLI's own hooks page says Antigravity replaces it (from 2026-06-18); it still runs.

## Install

The package is one extension, `harnesses/gemini-cli/` of a clone of the ways repository. Its hooks find `bin/ways-hook`
two folders up, so the extension must stay in the clone: link it, do not copy it. A harness may resolve a link to the
package's folder instead of the clone, and then the hooks' `../..` leaves the clone; this was not tried. The folder
variable `${extensionPath}` in the hooks is unconfirmed: it is from Gemini CLI's docs, not tried.

```text
git clone https://github.com/Liminal-Commons/ways <clone>
gemini extensions link <clone>/harnesses/gemini-cli
```

Needs `uv` on the path. A link or install at user level reaches every session of Gemini CLI on the account; on a shared
machine, say so first.

## What you get

1. **The always-on core at the start: met.** The `SessionStart` hook prints the core as JSON `additionalContext`, which
   its hooks docs give as the form by which text reaches the model; the first turn carries it, by the same docs (read
   from them, not tried).
2. **The time with each message: met.** The `BeforeAgent` hook prints the time the same way, for that turn only.
3. **The doc for each moment: met.** The extension's `skills/`, one for each doc; each names its doc in the clone.
4. **The two agents: met.** `fresh-check` and `piece`, in the extension's `agents/`, as Markdown.
5. **A pinned release: in part.** The pin is the clone's tag. `gemini extensions install` takes `--ref` for a tag, but
   what it does on `update` is not explained in the docs, and the manifest is in a subfolder, not at the repository's
   root, so this page does not use it.

## What differs

- The hooks take JSON; plain text would only show to the person.
- Not built: a `GEMINI.md` that imports the core with `@`. Whether `@` resolves inside an extension is unconfirmed, and
  the hook already carries the core.
- Not stated in the docs: whether relative links inside a skill work. The built skills give no relative path.
- The agents carry no `tools` list, so `fresh-check` is read-only by its words only. Gemini's tool names are not
  confirmed here.

## Take a release and pin

```text
git -C <clone> fetch --tags
git -C <clone> checkout <tag>
```

The extension is the clone, so the next session loads the tag. Then run `bin/ways-cite-check` in each project.

## Tried

Read from its docs, not tried. Only `gemini --version` (0.32.1) and `--help` were run here.
