"""Tests of bin/ways-hook: each harness's form, on Windows and POSIX forms of the folder, and the command itself."""

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parents[1] / "bin" / "ways-hook"
loader = SourceFileLoader("ways_hook", str(SCRIPT))
hook = module_from_spec(spec_from_loader("ways_hook", loader))
loader.exec_module(hook)

NOW = datetime(2026, 12, 15, 3, 4, tzinfo=timezone.utc)
STAMP = "The time now: 2026-12-15 03:04 UTC\n"


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "hooks").mkdir()
        (self.root / "hooks" / "core.md").write_bytes("# The core\n\nWords with a quote: it\u2019s.\n".encode("utf-8"))
        self.temp = self.root / "tmp"
        self.temp.mkdir()

    def render(self, harness, event, stdin="", root=None):
        return hook.render(harness, event, root or self.root, NOW, stdin, self.temp)


class FormsTest(Case):
    def test_plain_text_for_claude_code_codex_and_opencode(self):
        for harness in ("claude-code", "codex", "opencode"):
            self.assertEqual(self.render(harness, "prompt"), STAMP)
            core = self.render(harness, "session-start")
            self.assertTrue(core.startswith("# The core\n"))
            self.assertTrue(core.endswith(f"The ways folder: {self.root} (its docs in ways/, its commands in bin/)\n"))

    def test_gemini_takes_json_additional_context_on_both_events(self):
        prompt = json.loads(self.render("gemini-cli", "prompt"))
        self.assertEqual(prompt, {"hookSpecificOutput": {"hookEventName": "BeforeAgent", "additionalContext": STAMP}})
        start = json.loads(self.render("gemini-cli", "session-start"))["hookSpecificOutput"]
        self.assertEqual(start["hookEventName"], "SessionStart")
        self.assertIn("# The core", start["additionalContext"])

    def test_grok_build_gives_the_core_as_additional_context_and_has_no_prompt_hook(self):
        data = json.loads(self.render("grok-build", "session-start"))
        self.assertEqual(list(data), ["additional_context"])
        self.assertIn("# The core", data["additional_context"])
        with self.assertRaises(ValueError):
            self.render("grok-build", "prompt")

    def test_antigravity_gives_the_time_as_an_inject_step_once_a_prompt(self):
        first = json.loads(self.render("antigravity", "prompt", '{"lastUserInput": "hello"}'))
        self.assertEqual(first, {"injectSteps": [{"systemMessage": STAMP}]})
        self.assertEqual(json.loads(self.render("antigravity", "prompt", '{"lastUserInput": "hello"}')), {})
        again = json.loads(self.render("antigravity", "prompt", '{"lastUserInput": "another"}'))
        self.assertEqual(again, first)
        self.assertEqual(json.loads(self.render("antigravity", "prompt", '{"lastUserInput": "hello"}')), first)

    def test_antigravity_stamps_when_it_cannot_read_the_prompt(self):
        for stdin in ("", "not json", "[]", '{"other": 1}', '{"lastUserInput": ""}'):
            self.assertIn("injectSteps", json.loads(self.render("antigravity", "prompt", stdin)))

    def test_antigravity_has_no_session_start_and_an_unknown_harness_is_refused(self):
        with self.assertRaises(ValueError):
            self.render("antigravity", "session-start")
        with self.assertRaises(ValueError):
            self.render("cursor", "prompt")
        with self.assertRaises(ValueError):
            self.render("codex", "stop")


class FoldersTest(Case):
    def test_a_folder_with_a_space_or_a_drive_letter_is_named_as_it_is_and_utf8_is_read_whole(self):
        # The folder printed is the one the script sits in, as the platform writes it: backslashes on Windows,
        # slashes on POSIX; it is never rewritten.
        spaced = self.root / "a folder"
        (spaced / "hooks").mkdir(parents=True)
        (spaced / "hooks" / "core.md").write_bytes("caf\u00e9\n".encode("utf-8"))
        out = self.render("claude-code", "session-start", root=spaced)
        self.assertTrue(out.startswith("caf\u00e9\n"))
        self.assertIn(f"The ways folder: {spaced} (", out)
        self.assertEqual(json.loads(self.render("grok-build", "session-start", root=spaced))["additional_context"], out)


class CommandTest(unittest.TestCase):
    def run_hook(self, *args, stdin=""):
        return subprocess.run([sys.executable, "-X", "utf8", "-I", str(SCRIPT), *args], input=stdin.encode("utf-8"),
                              capture_output=True)

    def test_the_command_prints_the_real_core_and_the_time(self):
        done = self.run_hook("claude-code", "session-start")
        self.assertEqual(done.returncode, 0)
        text = done.stdout.decode("utf-8")
        self.assertEqual(text.replace("\r", ""), text)
        self.assertEqual(text, (HERE.parents[1] / "hooks" / "core.md").read_text(encoding="utf-8")
                         + f"\nThe ways folder: {SCRIPT.parents[1]} (its docs in ways/, its commands in bin/)\n")
        stamp = self.run_hook("codex", "prompt").stdout.decode("utf-8")
        self.assertRegex(stamp, r"^The time now: [0-9]{4}(-[0-9]{2}){2} [0-9]{2}[:][0-9]{2} UTC\n$")

    def test_a_wrong_call_exits_with_a_message(self):
        for args in ((), ("codex",), ("grok-build", "prompt")):
            done = self.run_hook(*args)
            self.assertNotEqual(done.returncode, 0)
            self.assertEqual(done.stdout, b"")


if __name__ == "__main__":
    unittest.main()
