"""Tests for the state check. Each finding has a case that must be caught and a case that must pass.

STATE files are written to a temporary folder by the tests. One test reads ways/the-record.md and fails if the limits
written there differ from the tool's.
"""

import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "state_check.py")
RECORD = os.path.join(HERE, "..", "..", "ways", "the-record.md")

sys.path.insert(0, HERE)
import state_check  # noqa: E402


def run(*args):
    """Run the tool as a person would; returns (exit code, output lines, stderr)."""
    done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, *args], capture_output=True)
    return done.returncode, done.stdout.decode("utf-8").splitlines(), done.stderr.decode("utf-8")


def state(opening=5, two=3, five=3, four="", history=False):
    """A STATE text: the opening, then sections 1 to 6 with the lengths asked for."""
    link = "[history](history/old.md)\n" if history else ""
    parts = ["# Project\n" + "text\n" * (opening - 1), "## 1. Aims\n\nwords\n\n"]
    parts.append("## 2. Decisions\n" + link + "line\n" * two + "\n")
    parts.append("## 3. What runs\n\nrow\n\n")
    parts.append("## 4. Waiting\n\n### Needs his word\n\n" + four + "\n")
    parts.append("## 5. Next\n" + link + "line\n" * five + "\n")
    parts.append("## 6. Other\n\nend\n")
    return "".join(parts)


class Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = self._tmp.name

    def write(self, name, text):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(text.encode("utf-8"))
        return path

    def kinds(self, path):
        code, lines, _ = run(path)
        return code, [line.split(": ")[1] for line in lines[:-1]], lines


class Lengths(unittest.TestCase):
    def test_limits_match_the_way(self):
        with open(RECORD, encoding="utf-8") as handle:
            text = " ".join(handle.read().split())
        found = re.search(r"\*\*Its opening, at most (\d+) lines:\*\*.*?\*\*2\. Decisions:\*\*.*?at most (\d+) lines"
                          r".*?\*\*5\. Next:\*\*.*?at most (\d+) lines", text)
        self.assertTrue(found, "the-record.md's *A project's STATE* does not give its lengths in the expected form")
        way = tuple(int(n) for n in found.groups())
        self.assertEqual(way, (state_check.OPENING_MAX, state_check.SECTION_MAX[2], state_check.SECTION_MAX[5]))


class Opening(Case):
    def test_over(self):
        code, kinds, lines = self.kinds(self.write("STATE.md", state(opening=21)))
        self.assertEqual((code, kinds), (1, ["opening"]))
        self.assertIn("STATE.md:1: opening: 21 lines", lines[0])

    def test_at_the_limit(self):
        self.assertEqual(self.kinds(self.write("STATE.md", state(opening=20)))[:2], (0, []))


class Sections(Case):
    def test_section_2_over(self):
        code, kinds, lines = self.kinds(self.write("STATE.md", state(two=400)))
        self.assertEqual((code, kinds), (1, ["section-length"]))
        self.assertIn("section 2", lines[0])

    def test_section_2_at_the_limit(self):
        # The heading counts: 399 body lines make 400.
        self.assertEqual(self.kinds(self.write("STATE.md", state(two=399)))[:2], (0, []))

    def test_section_5_over(self):
        code, kinds, lines = self.kinds(self.write("STATE.md", state(five=120)))
        self.assertEqual((code, kinds), (1, ["section-length"]))
        self.assertIn("section 5", lines[0])

    def test_history_link_excuses_it(self):
        self.assertEqual(self.kinds(self.write("STATE.md", state(two=500, five=300, history=True)))[:2], (0, []))

    def test_link_without_history_does_not(self):
        text = state(two=500).replace("## 2. Decisions\n", "## 2. Decisions\n[more](notes/old.md)\n")
        self.assertEqual(self.kinds(self.write("STATE.md", text))[:2], (1, ["section-length"]))

    def test_no_section_3(self):
        text = state().replace("## 3. What runs\n\nrow\n\n", "")
        self.assertEqual(self.kinds(self.write("STATE.md", text))[:2], (0, []))


class Sources(Case):
    def item(self, *lines):
        return "#### An item\nText.\n" + "".join(line + "\n" for line in lines)

    def test_missing_source(self):
        code, kinds, lines = self.kinds(self.write("STATE.md", state(four=self.item("- Page: https://x.example/p"))))
        self.assertEqual((code, kinds), (1, ["no-source"]))
        self.assertIn(": no-source: item has no", lines[0])

    def test_source_not_found(self):
        code, kinds, _ = self.kinds(self.write("STATE.md", state(four=self.item("- Source: `results/gone.md`"))))
        self.assertEqual((code, kinds), (1, ["source-not-found"]))

    def test_source_names_no_file(self):
        code, kinds, _ = self.kinds(self.write("STATE.md", state(four=self.item("- Source: the last section"))))
        self.assertEqual((code, kinds), (1, ["source-no-file"]))

    def test_no_proposals_set(self):
        self.write("docs/design.md", "design\n")
        text = state(four=self.item("- Source: [design](design.md)"))
        code, kinds, _ = self.kinds(self.write("docs/STATE.md", text))
        self.assertEqual((code, kinds), (1, ["no-proposal"]))

    def test_proposals_md_beside_mentions_it(self):
        self.write("docs/design.md", "design\n")
        self.write("docs/proposals.md", "# Proposals\n\n- design.md: waits\n")
        text = state(four=self.item("- Source: [design](design.md)"))
        self.assertEqual(self.kinds(self.write("docs/STATE.md", text))[:2], (0, []))

    def test_proposals_md_that_omits_it(self):
        self.write("docs/design.md", "design\n")
        self.write("docs/proposals.md", "# Proposals\n\n- other.md: waits\n")
        text = state(four=self.item("- Source: design.md"))
        self.assertEqual(self.kinds(self.write("docs/STATE.md", text))[:2], (1, ["no-proposal"]))

    def test_source_in_parent_and_proposals_md_in_parent(self):
        self.write("results/design.md", "design\n")
        self.write("proposals.md", "see design.md\n")
        text = state(four=self.item("- Source: `results/design.md`"))
        self.assertEqual(self.kinds(self.write("docs/STATE.md", text))[:2], (0, []))

    def test_source_in_a_proposals_folder(self):
        self.write("proposals/2026-12-09-design.md", "design\n")
        text = state(four=self.item("- Source: [d](proposals/2026-12-09-design.md#heading)"))
        self.assertEqual(self.kinds(self.write("STATE.md", text))[:2], (0, []))

    def test_several_files_each_checked(self):
        self.write("proposals/a.md", "a\n")
        text = state(four=self.item("- Source: `proposals/a.md`, `proposals/b.md`"))
        code, kinds, lines = self.kinds(self.write("STATE.md", text))
        self.assertEqual((code, kinds), (1, ["source-not-found"]))
        self.assertIn("proposals/b.md", lines[0])

    def test_a_link_to_a_web_page_is_not_a_file(self):
        text = state(four=self.item("- Source: [page](https://example.org/a.md)"))
        self.assertEqual(self.kinds(self.write("STATE.md", text))[:2], (1, ["source-no-file"]))

    def test_item_outside_section_4_is_not_checked(self):
        text = state().replace("## 5. Next\n", "## 5. Next\n#### Not waiting\nno source\n")
        self.assertEqual(self.kinds(self.write("STATE.md", text))[:2], (0, []))


class Usage(Case):
    def test_missing_file(self):
        code, lines, err = run(os.path.join(self.dir, "none.md"))
        self.assertEqual(code, 2)
        self.assertIn("none.md", err)

    def test_no_argument(self):
        self.assertEqual(run()[0], 2)

    def test_never_writes(self):
        text = state(opening=30)
        path = self.write("STATE.md", text)
        run(path)
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), text)

    def test_count_line(self):
        code, lines, _ = run(self.write("STATE.md", state(opening=30)))
        self.assertEqual(lines[-1], "state-check: 1 finding")


class Desk(Case):
    def test_desk_prints_the_findings_and_keeps_its_exit_code(self):
        desk = os.path.join(HERE, "..", "review-pages", "build_desk.py")
        head = os.path.join(HERE, "..", "review-pages", "head.html")
        path = self.write("STATE.md", state(opening=30))
        out = os.path.join(self.dir, "out", "index.html")
        os.makedirs(os.path.dirname(out))
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", desk, path, out, head, "test"], capture_output=True)
        lines = done.stdout.decode("utf-8").splitlines()
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8"))
        self.assertTrue(os.path.isfile(out))
        self.assertTrue(any(": opening: 30 lines" in line for line in lines))
        self.assertEqual(lines[-1], "state-check: 1 finding")


if __name__ == "__main__":
    unittest.main()
