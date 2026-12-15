"""Tests of the builder: its index, skills, core and agent, from a small made-up product."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_plugin  # noqa: E402
import ways_fixtures as fx  # noqa: E402

READ_WHEN = "the work touches alpha matters, which are many and varied, and which a session meets often in a day."


class Case(unittest.TestCase):
    def setUp(self):
        patches = [mock.patch.object(build_plugin, "CORE", fx.CORE),
                   mock.patch.object(build_plugin, "LENSES", fx.LENSES),
                   mock.patch.object(build_plugin, "PIECE", fx.PIECE)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def build(self, edits=(), write=True):
        root = fx.temp_product(self, edits)
        stale = build_plugin.stale_files(root, write=write)
        return root, stale

    def text(self, root, name):
        return (root / name).read_bytes().decode("utf-8")


class BuildTest(Case):
    def test_it_writes_every_file_once_and_then_finds_them_current(self):
        root, stale = self.build()
        own = ["agents/fresh-check.md", "agents/piece.md", "hooks/core.md", "hooks/hooks.json", "index.md",
               "skills/alpha/SKILL.md", "skills/beta/SKILL.md", "skills/principles/SKILL.md"]
        self.assertEqual(sorted(p for p in stale if not p.startswith("harnesses/")), own)
        self.assertEqual(sorted({p.split("/")[1] for p in stale if p.startswith("harnesses/")}),
                         ["antigravity", "codex", "gemini-cli", "grok-build", "opencode"])
        self.assertEqual(build_plugin.stale_files(root), [])

    def test_a_changed_doc_makes_its_files_stale_until_built_again(self):
        root, _ = self.build()
        (root / "ways/alpha.md").write_bytes(fx.ALPHA.replace("starting the first kind", "beginning the first kind")
                                             .encode("utf-8"))
        stale = build_plugin.stale_files(root)
        self.assertEqual(sorted(p for p in stale if not p.startswith("harnesses/")),
                         ["index.md", "skills/alpha/SKILL.md"])
        self.assertIn("harnesses/gemini-cli/skills/alpha/SKILL.md", stale)
        build_plugin.stale_files(root, write=True)
        self.assertEqual(build_plugin.stale_files(root), [])

    def test_a_skill_without_a_doc_is_stale(self):
        root, _ = self.build()
        (root / "skills/gone").mkdir()
        self.assertEqual(build_plugin.stale_files(root), ["skills/gone (no doc)"])

    def test_every_built_line_is_at_most_120_characters(self):
        root, _ = self.build()
        for name in ("index.md", "hooks/core.md", "agents/fresh-check.md", "skills/alpha/SKILL.md"):
            for line in self.text(root, name).splitlines():
                self.assertLessEqual(len(line), 120, line)

    def test_the_command_checks_and_builds(self):
        script = HERE / "build_plugin.py"
        with tempfile.TemporaryDirectory() as folder:
            tool = Path(folder) / "tools" / "plugin"
            tool.mkdir(parents=True)
            for name in ("build_plugin.py", "ways_index.py"):
                (tool / name).write_bytes((HERE / name).read_bytes())
            fx.write_product(folder)
            # The made-up product lacks the real CORE's ways, so the command refuses it, naming the way.
            done = subprocess.run([sys.executable, "-X", "utf8", "-I", str(tool / "build_plugin.py"), "--check"],
                                  capture_output=True)
            self.assertEqual(done.returncode, 1)
            self.assertIn("which tools/plugin/build_plugin.py's CORE names", done.stderr.decode("utf-8"))
        self.assertTrue(script.is_file())


class IndexTest(Case):
    def test_the_index_groups_by_doc_then_orders_by_question(self):
        root, _ = self.build()
        text = self.text(root, "index.md")
        self.assertLess(text.index("## Alpha (`ways/alpha.md`)"), text.index("## Beta (`ways/beta.md`)"))
        self.assertLess(text.index("## Beta (`ways/beta.md`)"), text.index("## Principles (`principles.md`)"))
        alpha = text[text.index("## Alpha"):text.index("## Beta")]
        self.assertLess(alpha.index("when is the first thing finished?"), alpha.index("where does the first thing go?"))

    def test_a_way_is_listed_with_its_moment_question_rung_doc_and_heading(self):
        root, _ = self.build()
        self.assertIn("- starting the first kind of work: **where does the first thing go?** Held by: advice. "
                      "(`ways/alpha.md`, *First way*)", self.text(root, "index.md"))
        self.assertIn("Held by: a check; advice for the rest.", self.text(root, "index.md"))

    def test_each_principle_lists_the_ways_that_serve_it(self):
        root, _ = self.build()
        text = self.text(root, "index.md")
        part = text[text.index("## What each principle settles"):text.index("## Ways that serve no principle")]
        self.assertIn("- **Keep it true**: what may I say is done?", part)
        keep = part[part.index("**Keep it true**"):part.index("**Spend in proportion**")]
        for name in ("First way", "Second way", "A fresh check before a design goes to the person"):
            self.assertIn(f"*{name}*", keep)
        self.assertNotIn("Third way", part)
        self.assertIn("**Spend in proportion**: how much do I spend?\n\n", part + "\n")

    def test_the_ways_that_serve_none_and_the_smaller_ways_are_listed(self):
        root, _ = self.build()
        text = self.text(root, "index.md")
        none = text[text.index("## Ways that serve no principle"):text.index("## Smaller ways")]
        self.assertIn("**Third way**", none)
        self.assertNotIn("First way", none)
        under = text[text.index("## Smaller ways"):]
        self.assertIn("- **First way** (`ways/alpha.md`, *First way*)\n  - Second way:", under)
        self.assertIn("- **Second way** (`ways/alpha.md`, *Second way*)\n  - Third way:", under)


class SkillTest(Case):
    def test_the_description_is_the_docs_read_when_line(self):
        root, _ = self.build()
        text = self.text(root, "skills/alpha/SKILL.md")
        head = " ".join(text[:text.index("\n---", 4)].split())
        self.assertEqual(head, "--- name: alpha description: >- Alpha: the ways of working for this. Read when the "
                               "work touches alpha matters, which are many and varied, and which a session meets "
                               "often in a day.")

    def test_the_body_lists_each_way_with_its_moment_and_question(self):
        root, _ = self.build()
        text = self.text(root, "skills/beta/SKILL.md")
        self.assertIn("- **Third way**. When: after the first kind of work. Question: what comes after the first kind "
                      "of work?", text)
        self.assertIn("`../../ways/beta.md`", text)
        self.assertIn("`../../principles.md`", self.text(root, "skills/principles/SKILL.md"))

    def test_a_description_over_400_characters_is_refused(self):
        long = "a moment of " + "very " * 90 + "long work."
        with self.assertRaises(SystemExit) as caught:
            self.build([("ways/alpha.md", READ_WHEN, long)])
        self.assertIn("description is", str(caught.exception))
        self.assertIn("over 400", str(caught.exception))

    def test_a_description_of_exactly_400_is_built(self):
        base = "Alpha: the ways of working for this. Read when "
        pad = "x" * (400 - len(base) - 1)
        root, _ = self.build([("ways/alpha.md", READ_WHEN, pad + ".")])
        self.assertIn("xxxx", self.text(root, "skills/alpha/SKILL.md"))


class CoreTest(Case):
    def test_the_core_holds_the_head_the_frame_the_answers_only_and_the_short_index(self):
        root, _ = self.build()
        text = self.text(root, "hooks/core.md")
        self.assertTrue(text.startswith(build_plugin.CORE_HEAD))
        self.assertIn("The frame these ways serve: Together, people and agents turn intent into work that is true and "
                      "costs no more than it\nneeds.\n", text)
        self.assertIn("## First way (ways/alpha.md)\n\nPut it in the first place.\nSay so.\n", text)
        self.assertIn("## Third way (ways/beta.md)\n\nBegin the next.\n", text)
        for left_out in ("it is found there", "*Since", "*Held by", "Second way", "Settles"):
            self.assertNotIn(left_out, text)
        self.assertLess(text.index("The frame"), text.index("## First way"))
        self.assertLess(text.index("## Third way"), text.index("## When to read which doc"))

    def test_the_short_index_names_each_doc_by_path_and_skill_and_cuts_its_read_when_line_to_14_words(self):
        root, _ = self.build()
        text = self.text(root, "hooks/core.md")
        self.assertIn("- `ways/alpha.md` (`ways:alpha`): the work touches alpha matters, which are many and varied, "
                      "and which a session...", text)
        self.assertIn("- `ways/beta.md` (`ways:beta`): the work touches beta matters.", text)
        self.assertIn("- `principles.md` (`ways:principles`): a design or a change needs a judgment of how.", text)

    def test_a_core_way_that_is_not_there_is_refused_by_name(self):
        with mock.patch.object(build_plugin, "CORE", [("ways/alpha.md", "No such way")]):
            with self.assertRaises(SystemExit) as caught:
                self.build()
        self.assertIn("no way 'No such way'", str(caught.exception))

    def test_a_missing_frame_or_read_when_line_is_refused(self):
        with self.assertRaises(SystemExit) as caught:
            self.build([("principles.md", "**The frame.**", "**The frame**")])
        self.assertIn("**The frame.**", str(caught.exception))
        with self.assertRaises(SystemExit) as caught:
            self.build([("ways/beta.md", "*Read when:* the work touches beta matters.", "")])
        self.assertIn("'*Read when:*' line", str(caught.exception))


class PieceAgentTest(Case):
    def test_the_agent_for_a_piece_carries_the_common_rules_joined_and_linked_from_agents(self):
        root, _ = self.build()
        text = self.text(root, "agents/piece.md")
        rules = text[text.index("## The common rules"):]
        self.assertIn("- keep to the piece ([alpha.md](../ways/alpha.md), *First way*);", rules)
        self.assertIn("- stop every process you start before you finish.", rules)
        self.assertNotIn("what to build", rules)
        self.assertIn("name: piece", text)
        self.assertIn("Built from `ways/beta.md`, *The brief*", text)

    def test_a_missing_list_of_common_rules_is_refused(self):
        with self.assertRaises(SystemExit) as caught:
            self.build([("ways/beta.md", "  2. **The common rules:**", "  2. **Other rules:**")])
        self.assertIn("no item starting 'The common rules:'", str(caught.exception))


class AgentTest(Case):
    def test_the_agent_lists_the_lenses_and_gains_the_decision_settled_twice(self):
        root, _ = self.build()
        text = self.text(root, "agents/fresh-check.md")
        lenses = text[text.index("## The lenses that recur"):]
        self.assertIn("- a term a stranger would not know ([alpha.md](../ways/alpha.md), *First way*);", lenses)
        self.assertIn("- a fact held twice ([beta.md](../ways/beta.md), *Third way*).", lenses)
        self.assertIn("- a decision settled by two ways ([the-record.md](../ways/the-record.md), *A decision reaches "
                      "every doc*)", lenses)
        self.assertLess(lenses.index("a fact held twice"), lenses.index("a decision settled by two ways"))
        self.assertIn("name: fresh-check", text)

    def test_the_lens_is_not_added_where_the_list_already_holds_it(self):
        root, _ = self.build([("ways/beta.md", "    - a fact held twice ([beta.md](beta.md), *Third way*).",
                               "    - a decision settled by two ways ([beta.md](beta.md), *Third way*).")])
        self.assertEqual(self.text(root, "agents/fresh-check.md").count("a decision settled by two ways"), 1)

    def test_a_missing_lens_list_is_refused(self):
        with self.assertRaises(SystemExit) as caught:
            self.build([("ways/beta.md", "**The lenses that recur,**", "**The faults that recur,**")])
        self.assertIn("no item starting", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
