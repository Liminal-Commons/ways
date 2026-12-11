"""Tests of the parser of the ways: what it reads of a doc, its fields, its links and its retired ways."""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ways_fixtures as fx  # noqa: E402
import ways_index  # noqa: E402


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.alpha = ways_index.parse_doc("ways/alpha.md", fx.ALPHA)

    def test_a_doc_has_a_title_an_opening_and_its_ways_in_order(self):
        self.assertEqual(self.alpha.title, "Alpha")
        self.assertIn("Opening of alpha.", "\n".join(self.alpha.opening))
        self.assertEqual([w.name for w in self.alpha.ways], ["First way", "Second way"])
        self.assertEqual(self.alpha.way("First way").line, 7)

    def test_a_way_reads_its_fields_in_order_with_their_lines(self):
        way = self.alpha.way("Second way")
        self.assertEqual([f.name for f in way.fields],
                         ["When", "Settles", "Answer", "Why", "Serves", "Within", "See also", "Since", "Held by"])
        self.assertEqual(way.text("Settles"), "when is the first thing finished?")
        self.assertEqual(way.get("When").line, way.line + 2)
        self.assertEqual(way.text("Since"), "proposed")
        self.assertIsNone(self.alpha.way("First way").get("Within"))

    def test_an_answer_runs_over_its_continuation_lines_and_dedents(self):
        first = self.alpha.way("First way").get("Answer")
        self.assertEqual(first.dedented(), ["Put it in the first place.", "Say so."])
        second = self.alpha.way("Second way").get("Answer")
        self.assertEqual(second.dedented(), ["1. Check it.", "2. Say what was checked."])
        self.assertEqual(self.alpha.way("First way").text("Answer"), "Put it in the first place. Say so.")

    def test_retired_is_not_a_way_and_its_entries_are_read(self):
        self.assertNotIn("Retired", [w.name for w in self.alpha.ways])
        (entry,) = self.alpha.retired
        self.assertEqual((entry.name, entry.date), ("An old way", "2026-12-08"))
        self.assertTrue(entry.successor.startswith("*First way*"))
        self.assertEqual(ways_index.parse_doc("x.md", fx.PRINCIPLES).retired, [])

    def test_a_heading_or_field_inside_a_code_fence_is_not_read(self):
        text = fx.ALPHA.replace("Say so.", "Say so.\n  ```\n## Not a way\n- *When:* nope\n  ```")
        doc = ways_index.parse_doc("ways/alpha.md", text)
        self.assertEqual([w.name for w in doc.ways], ["First way", "Second way"])
        self.assertEqual(len(doc.way("First way").fields), 7)

    def test_text_outside_the_fields_is_kept_as_stray(self):
        text = fx.ALPHA.replace("- *Held by:* advice\n\n## Second",
                                "- *Held by:* advice\n\nA stray paragraph.\n\n## Second")
        way = ways_index.parse_doc("ways/alpha.md", text).way("First way")
        self.assertEqual([t for _, t in way.stray], ["A stray paragraph."])

    def test_the_opening_gives_the_read_when_line_and_the_frame_sentence(self):
        principles = ways_index.parse_doc("principles.md", fx.PRINCIPLES)
        self.assertEqual(ways_index.opening_read_when(principles), "a design or a change needs a judgment of how.")
        self.assertEqual(ways_index.opening_frame(principles),
                         "Together, people and agents turn intent into work that is true and costs no more than it "
                         "needs.")
        self.assertIsNone(ways_index.opening_frame(self.alpha))

    def test_crlf_text_is_read_as_lines(self):
        doc = ways_index.parse_doc("ways/alpha.md", fx.ALPHA.replace("\n", "\r\n"))
        self.assertEqual(doc.way("First way").text("When"), "starting the first kind of work")


class LinkTest(unittest.TestCase):
    def test_links_read_with_and_without_a_doc_or_a_kind(self):
        link = ways_index.parse_link("[beta.md](beta.md), *Third way*, for what comes after")
        self.assertEqual((link.kind, link.href, link.heading), ("", "beta.md", "Third way"))
        link = ways_index.parse_link("narrows [ways/delegating.md](ways/delegating.md), *Which model*")
        self.assertEqual((link.kind, link.href, link.heading), ("narrows", "ways/delegating.md", "Which model"))
        link = ways_index.parse_link("adds to *A way*")
        self.assertEqual((link.kind, link.href, link.heading), ("adds to", "", "A way"))
        self.assertEqual(ways_index.parse_link("[x](x.md#anchor), *H*").href, "x.md")
        self.assertIsNone(ways_index.parse_link("no heading here"))
        link = ways_index.parse_link("narrows `ways/delegating.md`, *Which model*")
        self.assertEqual((link.kind, link.href, link.heading), ("narrows", "ways/delegating.md", "Which model"))

    def test_a_link_resolves_from_the_folder_of_its_doc(self):
        docs = ways_index.load(fx.write_product(self._dir()))
        by = {d.path: d for d in docs}
        alpha = by["ways/alpha.md"]
        way = alpha.way("First way")
        found = ways_index.find_target(by, alpha, ways_index.parse_link(way.text("Serves")))
        self.assertEqual(found.name, "Keep it true")
        self.assertEqual(found.doc, "principles.md")
        missing = ways_index.find_target(by, alpha, ways_index.parse_link("[nope.md](nope.md), *X*"))
        self.assertEqual(missing, "no doc nope.md")
        missing = ways_index.find_target(by, alpha, ways_index.parse_link("*X*"))
        self.assertEqual(missing, "no way *X* in ways/alpha.md")

    def _dir(self):
        import tempfile
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        return folder.name


class LoadTest(unittest.TestCase):
    def test_load_reads_ways_in_name_order_then_principles(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            docs = ways_index.load(fx.write_product(folder))
        self.assertEqual([d.path for d in docs], ["ways/alpha.md", "ways/beta.md", "principles.md"])


if __name__ == "__main__":
    unittest.main()
