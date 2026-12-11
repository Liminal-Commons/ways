"""Tests for the cite check. Each kind of citation has a case that must resolve and a case that must be reported.

Ways and Markdown files are made up in a temporary folder by the tests.
"""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "cite_check.py")
PRODUCT_WAYS = os.path.join(HERE, "..", "..", "ways")

RECORD = "# The record\n\n## One holder for each fact\n\ntext\n\n## A project's STATE\n\ntext\n\n## Retiring a way\n"
LEARNING = "# Learning\n\n## Trials\n\ntext\n\n```\n## Not a heading\n```\n"


def run(*args):
    """Run the tool as a person would; returns (exit code, output lines, stderr)."""
    done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, *args], capture_output=True)
    return done.returncode, done.stdout.decode("utf-8").splitlines(), done.stderr.decode("utf-8")


class Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = self._tmp.name
        self.write("ways/the-record.md", RECORD)
        self.write("ways/learning.md", LEARNING)

    def write(self, name, text):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(text.encode("utf-8"))
        return path

    def check(self, text, name="page.md"):
        path = self.write(name, text)
        code, lines, _ = run(path, "--ways", os.path.join(self.dir, "ways"))
        return code, lines


class Resolving(Case):
    def test_one_heading(self):
        code, lines = self.check("See `ways/the-record.md`, *A project's STATE*.\n")
        self.assertEqual((code, lines), (0, ["cite-check: 1 citation, 0 not found"]))

    def test_doc_alone(self):
        self.assertEqual(self.check("Read `ways/learning.md` first.\n"), (0, ["cite-check: 1 citation, 0 not found"]))

    def test_headings_joined_by_and_and_commas(self):
        text = ("`ways/the-record.md`, *One holder for each fact*, *A project's STATE* and *Retiring a way*; and "
                "`ways/the-record.md`, *A project's STATE*, and *Retiring a way*.\n")
        self.assertEqual(self.check(text), (0, ["cite-check: 5 citations, 0 not found"]))

    def test_wrapped_across_lines(self):
        text = "As in `ways/the-record.md`, *A project's\nSTATE* and\n*Retiring a\nway*.\n"
        self.assertEqual(self.check(text), (0, ["cite-check: 2 citations, 0 not found"]))

    def test_nothing_cited(self):
        self.assertEqual(self.check("No citation here, only `code` and *emphasis*.\n"),
                         (0, ["cite-check: 0 citations, 0 not found"]))


class Reporting(Case):
    def test_missing_heading(self):
        code, lines = self.check("one\nSee `ways/the-record.md`, *Retiring a Way*.\n")
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].endswith("page.md:2: the-record.md, *Retiring a Way*: not found"), lines)
        self.assertEqual(lines[1], "cite-check: 1 citation, 1 not found")

    def test_missing_doc_with_heading(self):
        code, lines = self.check("See `ways/gone.md`, *Anything*.\n")
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].endswith("page.md:1: gone.md, *Anything*: not found"), lines)

    def test_missing_doc_alone(self):
        code, lines = self.check("See `ways/gone.md`.\n")
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].endswith("page.md:1: gone.md: not found"), lines)

    def test_only_the_bad_heading_of_several(self):
        code, lines = self.check("`ways/the-record.md`, *A project's STATE* and *Nope*.\n")
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 2)
        self.assertIn("*Nope*", lines[0])
        self.assertEqual(lines[1], "cite-check: 2 citations, 1 not found")

    def test_line_is_where_the_doc_stands_in_a_wrapped_paragraph(self):
        code, lines = self.check("Intro text\nmore text `ways/learning.md`,\n*Missing*.\n")
        self.assertEqual(code, 1)
        self.assertIn("page.md:2:", lines[0])

    def test_heading_in_a_code_block_of_the_way_is_not_a_heading(self):
        code, lines = self.check("`ways/learning.md`, *Not a heading*\n")
        self.assertEqual(code, 1)

    def test_citation_in_a_fenced_block_is_not_read(self):
        text = "```\n`ways/gone.md`, *Anything*\n```\n"
        self.assertEqual(self.check(text), (0, ["cite-check: 0 citations, 0 not found"]))

    def test_a_citation_does_not_run_into_the_next_paragraph(self):
        code, lines = self.check("`ways/learning.md`,\n\n*Nope*\n")
        self.assertEqual((code, lines[-1]), (0, "cite-check: 1 citation, 0 not found"))


class Walking(Case):
    def test_folder_is_walked_for_markdown(self):
        self.write("docs/a.md", "`ways/learning.md`, *Trials*\n")
        self.write("docs/deep/b.md", "`ways/learning.md`, *Gone*\n")
        self.write("docs/c.txt", "`ways/learning.md`, *Gone*\n")
        code, lines, _ = run(os.path.join(self.dir, "docs"), "--ways", os.path.join(self.dir, "ways"))
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 2)
        self.assertIn("b.md:1:", lines[0])
        self.assertEqual(lines[1], "cite-check: 2 citations, 1 not found")

    def test_default_ways_is_the_products(self):
        path = self.write("page.md", "`ways/the-record.md`, *A project's STATE* and `ways/nothing-here.md`\n")
        self.assertTrue(os.path.isdir(PRODUCT_WAYS))
        code, lines, _ = run(path)
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "cite-check: 2 citations, 1 not found")
        self.assertIn("nothing-here.md: not found", lines[0])


class Usage(Case):
    def test_missing_path(self):
        code, _, err = run(os.path.join(self.dir, "none.md"))
        self.assertEqual(code, 2)
        self.assertIn("none.md", err)

    def test_missing_ways_folder(self):
        path = self.write("page.md", "text\n")
        self.assertEqual(run(path, "--ways", os.path.join(self.dir, "nowhere"))[0], 2)

    def test_no_argument(self):
        self.assertEqual(run()[0], 2)

    def test_never_writes(self):
        text = "`ways/gone.md`, *Anything*\n"
        path = self.write("page.md", text)
        run(path, "--ways", os.path.join(self.dir, "ways"))
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), text)


if __name__ == "__main__":
    unittest.main()
