"""Tests of the builds for the five harnesses besides Claude Code, from a small made-up product."""

import json
import sys
import tomllib
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_plugin  # noqa: E402
import ways_fixtures as fx  # noqa: E402

PLUGINS = ("gemini-cli", "antigravity", "grok-build", "codex")


class Case(unittest.TestCase):
    def setUp(self):
        for name, value in (("CORE", fx.CORE), ("LENSES", fx.LENSES), ("PIECE", fx.PIECE)):
            patch = mock.patch.object(build_plugin, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.root = fx.temp_product(self)
        build_plugin.stale_files(self.root, write=True)

    def text(self, name):
        return (self.root / name).read_bytes().decode("utf-8")

    def json(self, name):
        return json.loads(self.text(name))


class PackageTest(Case):
    def test_every_harness_has_its_skills_and_agents_and_check_finds_them_current(self):
        for harness in (*PLUGINS, "opencode"):
            for doc in ("alpha", "beta", "principles"):
                self.assertTrue((self.root / f"harnesses/{harness}/skills/{doc}/SKILL.md").is_file(), harness)
            self.assertTrue((self.root / f"harnesses/{harness}/agents").is_dir())
        self.assertEqual(build_plugin.stale_files(self.root), [])

    def test_a_package_file_changed_by_hand_is_stale_in_each_of_the_five(self):
        for harness, name in (("gemini-cli", "gemini-extension.json"), ("antigravity", "AGENTS.md"),
                              ("grok-build", "hooks/hooks.json"), ("codex", "agents/piece.toml"),
                              ("opencode", "plugins/ways.js")):
            path = self.root / "harnesses" / harness / name
            path.write_bytes(path.read_bytes() + b" ")
            self.assertEqual(build_plugin.stale_files(self.root), [f"harnesses/{harness}/{name}"])
            build_plugin.stale_files(self.root, write=True)
        folder = self.root / "harnesses/opencode/skills/gone"
        folder.mkdir()
        self.assertEqual(build_plugin.stale_files(self.root), ["harnesses/opencode/skills/gone (no doc)"])

    def test_a_skills_pointer_names_the_doc_in_the_clone_not_a_relative_path(self):
        text = " ".join(self.text("harnesses/codex/skills/alpha/SKILL.md").split())
        self.assertIn("`ways/alpha.md` at the root of the ways repository, in the ways' clone", text)
        self.assertNotIn("../../", text)
        self.assertIn("../../ways/alpha.md", self.text("skills/alpha/SKILL.md"))

    def test_the_manifests_take_the_plugins_version(self):
        for harness, name in (("gemini-cli", "gemini-extension.json"), ("antigravity", "plugin.json"),
                              ("grok-build", ".cursor-plugin/plugin.json"), ("codex", ".codex-plugin/plugin.json")):
            data = self.json(f"harnesses/{harness}/{name}")
            self.assertEqual((data["name"], data["version"]), ("ways", "1.2.3"))

    def test_a_missing_plugin_manifest_is_refused(self):
        (self.root / ".claude-plugin/plugin.json").unlink()
        with self.assertRaises(SystemExit):
            build_plugin.stale_files(self.root)

    def test_every_built_line_of_a_package_text_is_at_most_120_characters(self):
        for harness in (*PLUGINS, "opencode"):
            for path in (self.root / "harnesses" / harness).rglob("*.md"):
                for line in path.read_text(encoding="utf-8").splitlines():
                    self.assertLessEqual(len(line), 120, f"{path.name}: {line}")


class HooksTest(Case):
    def command(self, harness, event):
        data = self.json(f"harnesses/{harness}/hooks/hooks.json")["hooks"][event]
        entry = data[0] if harness == "grok-build" else data[0]["hooks"][0]
        return entry["command"]

    def test_each_hook_calls_bin_ways_hook_through_uv_with_its_harness_and_event(self):
        expected = {"gemini-cli": (("SessionStart", "session-start"), ("BeforeAgent", "prompt")),
                    "antigravity": (("PreInvocation", "prompt"),),
                    "grok-build": (("sessionStart", "session-start"),),
                    "codex": (("SessionStart", "session-start"), ("UserPromptSubmit", "prompt"))}
        for harness, events in expected.items():
            hooks = self.json(f"harnesses/{harness}/hooks/hooks.json")["hooks"]
            self.assertEqual(sorted(hooks), sorted(e for e, _ in events))
            for event, kind in events:
                command = self.command(harness, event)
                self.assertTrue(command.startswith("uv run --no-project python -X utf8 -I \""), command)
                self.assertIn('/../../bin/ways-hook" ' + f"{harness} {kind}", command)
        self.assertIn("${extensionPath}", self.command("gemini-cli", "SessionStart"))

    def test_claude_codes_hooks_call_the_script_and_the_start_falls_back_to_the_core_without_uv(self):
        hooks = self.json("hooks/hooks.json")["hooks"]
        script = 'uv run --no-project python -X utf8 -I "${CLAUDE_PLUGIN_ROOT}/bin/ways-hook" claude-code '
        start = hooks["SessionStart"][0]["hooks"][0]["command"]
        self.assertTrue(start.startswith(script + "session-start || { cat "), start)
        self.assertIn('cat "${CLAUDE_PLUGIN_ROOT}/hooks/core.md"; printf ', start)
        self.assertIn("The ways folder: %s", start)
        self.assertTrue(start.endswith('"${CLAUDE_PLUGIN_ROOT}"; }'), start)
        # The time has no fallback: it is the script's alone.
        self.assertEqual(hooks["UserPromptSubmit"][0]["hooks"][0]["command"], script + "prompt")


class InlinedCoreTest(Case):
    def test_agents_md_holds_the_core_whole_for_the_four_without_an_import(self):
        core = self.text("hooks/core.md")
        for harness in ("antigravity", "grok-build", "codex", "opencode"):
            text = self.text(f"harnesses/{harness}/AGENTS.md")
            self.assertTrue(text.startswith(core.rstrip("\n")))
            self.assertIn("The ways folder is the ways' clone", text)
        self.assertFalse((self.root / "harnesses/gemini-cli/AGENTS.md").exists())

    def test_a_link_to_a_way_resolves_from_the_packages_folder(self):
        core = "See [writing.md](writing.md), *Plain*, and [principles.md](principles.md), and [x](https://a.b/c.md).\n"
        text = build_plugin.agents_md(core)
        self.assertIn("[writing.md](../../ways/writing.md)", text)
        self.assertIn("[principles.md](../../principles.md)", text)
        self.assertIn("(https://a.b/c.md)", text)


class AgentFormsTest(Case):
    def test_codexs_agents_are_toml_with_the_text_as_developer_instructions(self):
        for name in ("fresh-check", "piece"):
            data = tomllib.loads(self.text(f"harnesses/codex/agents/{name}.toml"))
            self.assertEqual(data["name"], name)
            self.assertIn("ways' clone", data["developer_instructions"])
            self.assertIn("never edit this file by hand", " ".join(data["developer_instructions"].split()))
            self.assertNotIn("\n", data["description"])
        self.assertFalse((self.root / "harnesses/codex/agents/piece.md").exists())

    def test_the_others_are_markdown_with_their_own_front_matter(self):
        self.assertIn("name: piece\n", self.text("harnesses/gemini-cli/agents/piece.md"))
        self.assertIn("readonly: true", self.text("harnesses/grok-build/agents/fresh-check.md"))
        self.assertNotIn("readonly", self.text("harnesses/grok-build/agents/piece.md"))
        opencode = self.text("harnesses/opencode/agents/piece.md")
        self.assertIn("mode: subagent", opencode)
        self.assertNotIn("name:", opencode)
        self.assertNotIn("tools:", self.text("harnesses/gemini-cli/agents/fresh-check.md"))

    def test_an_agent_names_the_docs_in_the_clone_and_claude_codes_stays_one_folder_up(self):
        self.assertIn("](ways/alpha.md)", self.text("harnesses/gemini-cli/agents/fresh-check.md"))
        self.assertNotIn("../ways/", self.text("harnesses/gemini-cli/agents/fresh-check.md"))
        self.assertIn("](../ways/alpha.md)", self.text("agents/fresh-check.md"))
        self.assertIn("tools: Read, Grep, Glob, Bash, WebFetch", self.text("agents/fresh-check.md"))


class OpencodeTest(Case):
    def test_the_plugin_runs_the_script_for_the_time(self):
        text = self.text("harnesses/opencode/plugins/ways.js")
        self.assertIn('"opencode", "prompt"', text)
        self.assertIn("../../../bin/ways-hook", text)
        self.assertIn("never edit this file by hand", text)


if __name__ == "__main__":
    unittest.main()
