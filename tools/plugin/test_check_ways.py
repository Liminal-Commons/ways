"""Tests of the check of the ways: each refused finding and each reported note, from small made-up products, and the
check of a project's page (also through bin/ways-index)."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_plugin  # noqa: E402
import check_ways  # noqa: E402
import ways_fixtures as fx  # noqa: E402

ALPHA = "ways/alpha.md"
BETA = "ways/beta.md"
PRIN = "principles.md"


class Case(unittest.TestCase):
    def check(self, *edits, files=None):
        root = fx.temp_product(self, edits, files)
        return check_ways.check_product(root, built=False)

    def refused(self, *edits, expect, files=None):
        findings, _ = self.check(*edits, files=files)
        text = "\n".join(check_ways.show(*f) for f in findings)
        self.assertEqual(len([f for f in findings if expect in f[2]]), 1, f"{expect!r} in:\n{text}")
        return findings

    def reported(self, *edits, expect):
        findings, reports = self.check(*edits)
        self.assertEqual(findings, [])
        self.assertEqual(len([r for r in reports if expect in r[2]]), 1, reports)
        return reports


class ShapeTest(Case):
    def test_the_fixture_passes_and_reports_only_the_way_that_serves_none(self):
        findings, reports = self.check()
        self.assertEqual(findings, [])
        self.assertEqual([r[2] for r in reports], ["Third way: serves no principle"])

    def test_a_missing_field_is_refused_at_the_way(self):
        found = self.refused((ALPHA, "- *Why:* it is found there.\n", ""), expect="missing field *Why:*")
        self.assertEqual(found[0][:2], (ALPHA, 7))

    def test_a_missing_optional_field_is_not_refused(self):
        self.assertEqual(self.check((ALPHA, "- *Within:* *First way*\n", ""))[0], [])

    def test_a_field_out_of_order_is_refused_at_its_line(self):
        found = self.refused((ALPHA, "- *When:* starting the first kind of work\n- *Settles:* where does the first "
                             "thing go?\n", "- *Settles:* where does the first thing go?\n- *When:* starting the first "
                             "kind of work\n"), expect="*When:* is out of order")
        self.assertEqual(found[0][0], ALPHA)

    def test_a_field_written_twice_is_refused(self):
        self.refused((ALPHA, "- *Since:* 2026-12-01\n", "- *Since:* 2026-12-01\n- *Since:* 2026-12-02\n"),
                     expect="*Since:* written twice")

    def test_a_field_with_nothing_in_it_is_refused(self):
        self.refused((ALPHA, "- *Why:* it is found there.", "- *Why:*"), expect="*Why:* is empty")
        self.refused((ALPHA, "- *Held by:* advice\n\n## Second", "- *Held by:*\n\n## Second"),
                     expect="*Held by:* is empty")

    def test_text_outside_the_fields_and_an_unknown_field_are_refused(self):
        self.refused((ALPHA, "- *Held by:* advice\n\n## Second", "- *Held by:* advice\n\nA stray line.\n\n## Second"),
                     expect="text outside the fields: A stray line.")
        self.refused((ALPHA, "- *Held by:* advice\n\n## Second", "- *Held by:* advice\n- *Mood:* calm\n\n## Second"),
                     expect="text outside the fields: - *Mood:* calm")

    def test_a_when_over_twelve_words_is_refused_and_twelve_is_not(self):
        twelve = "one two three four five six seven eight nine ten eleven twelve"
        self.assertEqual(self.check((ALPHA, "starting the first kind of work", twelve))[0], [])
        self.refused((ALPHA, "starting the first kind of work", twelve + " thirteen"), expect="13 words, at most 12")

    def test_a_settles_that_is_not_one_question_is_refused(self):
        self.refused((ALPHA, "where does the first thing go?", "where does the first thing go."),
                     expect="*Settles:* is not one question")
        self.refused((ALPHA, "where does the first thing go?", "where? and when?"),
                     expect="*Settles:* is not one question")

    def test_a_since_must_be_a_date_or_proposed(self):
        self.refused((ALPHA, "- *Since:* 2026-12-01", "- *Since:* last week"), expect="*Since:* is neither a date")
        self.refused((ALPHA, "- *Since:* 2026-12-01", "- *Since:* 2026-13-45"), expect="*Since:* is neither a date")
        self.refused((ALPHA, "- *Since:* 2026-12-01", "- *Since:* 2026-12-01 and 2026-12-05"),
                     expect="*Since:* is neither a date")
        self.assertEqual(self.check((ALPHA, "- *Since:* 2026-12-01", "- *Since:* proposed"))[0], [])

    def test_a_name_used_twice_is_refused(self):
        self.refused((BETA, "## Third way", "## First way"), expect="the name is used twice")


class QuestionTest(Case):
    def test_the_same_question_in_two_docs_is_refused_whatever_its_small_words_and_case(self):
        self.refused((BETA, "what comes after the first kind of work?", "Where does THE first thing go?"),
                     expect="its question is also held by First way")

    def test_the_same_question_in_one_doc_is_refused(self):
        self.refused((ALPHA, "when is the first thing finished?", "where does the first thing go"
                      "?"), expect="its question is also held by First way")

    def test_two_questions_that_share_most_words_are_reported_not_refused(self):
        self.reported((ALPHA, "when is the first thing finished?", "where does the first thing go now?"),
                      expect="shares most of its words with First way")

    def test_different_questions_are_neither(self):
        findings, reports = self.check()
        self.assertEqual([r for r in reports if "shares" in r[2]], [])


class LinkTest(Case):
    def test_within_naming_a_missing_way_or_doc_is_refused(self):
        self.refused((ALPHA, "- *Within:* *First way*", "- *Within:* *No such way*"),
                     expect="*Within:* no way *No such way* in ways/alpha.md")
        self.refused((ALPHA, "- *Within:* *First way*", "- *Within:* [gamma.md](gamma.md), *First way*"),
                     expect="*Within:* no doc gamma.md")

    def test_a_link_with_no_heading_is_refused(self):
        self.refused((ALPHA, "- *Within:* *First way*", "- *Within:* [beta.md](beta.md)"),
                     expect="*Within:* names no way")

    def test_see_also_that_does_not_resolve_is_refused(self):
        self.refused((ALPHA, "[beta.md](beta.md), *Third way*", "[beta.md](beta.md), *Fourth way*"),
                     expect="*See also:* no way *Fourth way* in ways/beta.md")

    def test_a_within_chain_that_loops_is_refused_at_each_way_on_it(self):
        edits = ((ALPHA, "- *Within:* *First way*", "- *Within:* [beta.md](beta.md), *Third way*"),
                 (BETA, "- *Within:* [alpha.md](alpha.md), *Second way*",
                  "- *Within:* [alpha.md](alpha.md), *First way*"),
                 (ALPHA, "- *Since:* 2026-12-01", "- *Within:* *Second way*\n- *Since:* 2026-12-01"))
        findings, _ = self.check(*edits)
        self.assertEqual(sorted(f[2] for f in findings),
                         sorted(f"{name}: *Within:* loops back to it" for name in ("First way", "Second way",
                                                                                   "Third way")))

    def test_a_way_within_itself_loops(self):
        self.refused((ALPHA, "- *Within:* *First way*", "- *Within:* *Second way*"),
                     expect="Second way: *Within:* loops")

    def test_a_way_leading_into_a_loop_but_not_on_it_is_not_refused_for_it(self):
        edits = ((ALPHA, "- *Within:* *First way*", "- *Within:* *Third way*"),)
        findings, _ = self.check(*edits)
        self.assertEqual([f for f in findings if "loops" in f[2]], [], findings)

    def test_serves_must_name_a_principle(self):
        self.refused((ALPHA, "- *Serves:* [principles.md](../principles.md), *Keep it true*\n- *Since:* 2026-12-01",
                      "- *Serves:* [principles.md](../principles.md), *Nothing*\n- *Since:* 2026-12-01"),
                     expect="*Serves:* no way *Nothing* in principles.md")
        self.refused((ALPHA, "- *Serves:* [principles.md](../principles.md), *Keep it true*\n- *Since:* 2026-12-01",
                      "- *Serves:* [alpha.md](alpha.md), *Second way*\n- *Since:* 2026-12-01"),
                     expect="*Serves:* *Second way* is not a principle")
        self.refused((ALPHA, "- *Serves:* [principles.md](../principles.md), *Keep it true*\n- *Since:* 2026-12-01",
                      "- *Serves:* the idea of it\n- *Since:* 2026-12-01"), expect="*Serves:* names no principle")

    def test_the_frame_is_served_only_by_a_way_of_principles_with_no_within(self):
        self.refused((ALPHA, "- *Serves:* [principles.md](../principles.md), *Keep it true*\n- *Since:* 2026-12-01",
                      "- *Serves:* the frame, *true*\n- *Since:* 2026-12-01"), expect="is for a way of principles.md")
        self.refused((PRIN, "- *Serves:* the frame, *true*",
                      "- *Within:* *Spend in proportion*\n- *Serves:* the frame, *true*"),
                     expect="*Serves:* the frame is for a way of principles.md with no *Within:*")

    def test_the_frames_clause_must_be_in_the_frame(self):
        self.refused((PRIN, "the frame, *true*", "the frame, *joyful*"), expect="clause *joyful* is not in the frame")
        self.refused((PRIN, "the frame, *true*", "the frame"), expect="names no *clause*")

    def test_a_way_in_principles_may_serve_a_principle(self):
        edits = ((PRIN, "## Retired", "## One more\n\n- *When:* adding one more\n- *Settles:* is one more fine?\n"
                  "- *Answer:* No.\n- *Why:* drift.\n- *Serves:* *Keep it true*\n- *Since:* 2026-12-10\n"
                  "- *Held by:* advice\n\n## Retired"),)
        self.assertEqual(self.check(*edits)[0], [])


class RetiredTest(Case):
    def test_a_retired_way_must_have_a_date_and_a_successor_that_exists(self):
        old = "Retired 2026-12-08. Replaced by *First way*: the first place holds it."
        self.refused((ALPHA, old, "Replaced by *First way*."), expect="no date")
        self.refused((ALPHA, old, "Retired 2026-12-08."), expect="names no successor")
        self.refused((ALPHA, old, "Retired 2026-12-08. Replaced by *Lost way*."), expect="successor: no way *Lost way*")
        self.refused((ALPHA, old, "Retired 2026-12-08. Replaced by [gone.md](gone.md), *X*."),
                     expect="successor: no doc gone.md")

    def test_a_successor_in_another_doc_resolves(self):
        old = "Replaced by *First way*"
        self.assertEqual(self.check((ALPHA, old, "Replaced by [beta.md](beta.md), *Third way*"))[0], [])


class ReportTest(Case):
    def test_a_long_answer_is_reported_not_refused(self):
        lines = "\n".join(f"  {n}. step" for n in range(1, 14))
        self.reported((ALPHA, "- *Answer:* Put it in the first place.\n  Say so.", "- *Answer:*\n" + lines),
                      expect="*Answer:* runs 13 lines")

    def test_twelve_lines_are_not_reported(self):
        lines = "\n".join(f"  {n}. step" for n in range(1, 13))
        _, reports = self.check((ALPHA, "- *Answer:* Put it in the first place.\n  Say so.", "- *Answer:*\n" + lines))
        self.assertEqual([r for r in reports if "runs" in r[2]], [])

    def test_a_way_serving_none_is_reported(self):
        self.reported((ALPHA, "- *Serves:* [principles.md](../principles.md), *Keep it true*\n- *Since:* 2026-12-01",
                      "- *Serves:* none\n- *Since:* 2026-12-01"), expect="First way: serves no principle")


class BuiltTest(Case):
    def test_a_built_file_out_of_date_is_refused_and_a_current_one_is_not(self):
        root = fx.temp_product(self)
        with mock.patch.object(build_plugin, "CORE", fx.CORE), mock.patch.object(build_plugin, "LENSES", fx.LENSES), \
                mock.patch.object(build_plugin, "PIECE", fx.PIECE):
            build_plugin.stale_files(root, write=True)
            self.assertEqual(check_ways.check_product(root)[0], [])
            (root / "index.md").write_bytes(b"old\n")
            findings, _ = check_ways.check_product(root)
        self.assertEqual(findings, [("index.md", 0, "built file out of date: run tools/plugin/build_plugin.py")])

    def test_a_build_that_refuses_is_a_finding(self):
        root = fx.temp_product(self)
        findings, _ = check_ways.check_product(root)  # the real CORE names ways the fixture lacks
        self.assertEqual(len(findings), 1)
        self.assertIn("the build refused", findings[0][2])


PAGE = """# A project's ways

## Narrow the first thing

- *When:* starting the first kind of work here
- *Settles:* where does the first thing go?
- *Answer:* Put it in the project's own place.
- *Why:* this project keeps it there.
- *Serves:* [principles.md](principles.md), *Keep it true*
- *Within:* narrows [ways/alpha.md](ways/alpha.md), *First way*
- *Since:* 2026-12-10
- *Held by:* advice

## Add a thing

- *When:* a thing of this project's own turns up
- *Settles:* what do we do with a thing of ours?
- *Answer:* Keep it.
- *Why:* it is ours.
- *Serves:* none
- *Within:* adds to [ways/beta.md](ways/beta.md), *Third way*
- *Since:* proposed
- *Held by:* advice
"""


class PageTest(Case):
    def page(self, text=PAGE, *edits):
        root = fx.temp_product(self)
        for old, new in edits:
            assert old in text, old
            text = text.replace(old, new, 1)
        page = root / "docs-page.md"
        page.write_bytes(text.encode("utf-8"))
        return check_ways.check_page(page, root)

    def test_a_good_page_passes(self):
        findings, reports = self.page()
        self.assertEqual(findings, [])
        self.assertEqual([r[2] for r in reports], ["Add a thing: serves no principle"])

    def test_the_same_question_as_a_general_way_is_refused_unless_it_narrows_that_way(self):
        findings, _ = self.page(PAGE, ("narrows [ways/alpha.md](ways/alpha.md), *First way*",
                                       "adds to [ways/alpha.md](ways/alpha.md), *First way*"))
        self.assertEqual([f[2] for f in findings],
                         ["Narrow the first thing: its question is also held by First way (ways/alpha.md:7)"])
        findings, _ = self.page(PAGE, ("narrows [ways/alpha.md](ways/alpha.md), *First way*",
                                       "narrows [ways/beta.md](ways/beta.md), *Third way*"))
        self.assertEqual(len(findings), 1)

    def test_links_resolve_against_the_general_ways_from_the_products_root(self):
        findings, _ = self.page(PAGE, ("*First way*\n", "*No such way*\n"))
        self.assertEqual([f[2] for f in findings if "Within" in f[2]],
                         ["Narrow the first thing: *Within:* no way *No such way* in ways/alpha.md"])

    def test_a_page_cannot_serve_the_frame_and_has_all_the_fields(self):
        findings, _ = self.page(PAGE, ("*Keep it true*", "*Keep it true*\n- *Serves:* the frame, *true*"))
        self.assertTrue(any("written twice" in f[2] for f in findings))
        findings, _ = self.page(PAGE, ("- *Serves:* [principles.md](principles.md), *Keep it true*",
                                       "- *Serves:* the frame, *true*"))
        self.assertTrue(any("is for a way of principles.md" in f[2] for f in findings))
        findings, _ = self.page(PAGE, ("- *Why:* it is ours.\n", ""))
        self.assertEqual([f[2] for f in findings], ["Add a thing: missing field *Why:*"])

    def test_a_page_keeps_parts_of_its_own_with_ways_under_them(self):
        text = ("# A project's ways\n\nOpening.\n\n## Working here\n\n" + PAGE.split("\n", 2)[2].replace("## ", "### ")
                + "\n## The record\n\n| Fact | Holder |\n|---|---|\n| a | b |\n\n## Retired\n\n"
                "- **An old way**, written before the shape: replaced by the record.\n")
        findings, reports = self.page(text)
        self.assertEqual(findings, [])
        self.assertEqual(sorted(r[2].split(":")[0] for r in reports), ["Add a thing", "retired entry An old way"])

    def test_findings_are_named_by_the_pages_own_path(self):
        findings, _ = self.page(PAGE, ("- *Why:* it is ours.\n", ""))
        self.assertTrue(findings[0][0].endswith("docs-page.md"))


def bash():
    return shutil.which("bash")


class CommandTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def run_script(self, *args):
        script = HERE / "check_ways.py"
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", str(script), *args], capture_output=True)
        return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")

    def test_exit_codes_and_output_lines(self):
        root = fx.write_product(self.dir / "p", edits=[(ALPHA, "- *Why:* it is found there.\n", "")])
        page = self.dir / "page.md"
        page.write_bytes(PAGE.encode("utf-8"))
        code, out, _ = self.run_script("--root", str(root), "--page", str(page))
        self.assertEqual((code, out.splitlines()[-1]), (0, "check_ways: 0 finding(s), 1 report(s)"))
        fx.write_product(root)
        code, out, _ = self.run_script("--root", str(root))
        self.assertEqual(code, 1)  # the build of the made-up product names ways the real CORE needs
        self.assertIn("tools/plugin/build_plugin.py:0: the build refused", out)
        self.assertEqual(self.run_script("--nonsense")[0], 2)
        self.assertEqual(self.run_script("--page", str(self.dir / "none.md"))[0], 2)

    @unittest.skipUnless(bash(), "bash is needed to run bin/ways-index")
    def test_bin_ways_index_runs_the_check_on_a_page(self):
        script = HERE.parent.parent / "bin" / "ways-index"
        self.assertTrue(script.is_file())
        root = fx.write_product(self.dir / "p")
        page = self.dir / "page.md"
        page.write_bytes(PAGE.replace("*Why:* it is ours.", "*Why:* it is ours.\n- *Why:* twice").encode("utf-8"))
        done = subprocess.run([bash(), script.as_posix(), page.as_posix(), "--root", root.as_posix()],
                              capture_output=True)
        out = done.stdout.decode("utf-8")
        self.assertEqual(done.returncode, 1, out + done.stderr.decode("utf-8"))
        self.assertIn("written twice", out)


if __name__ == "__main__":
    unittest.main()
