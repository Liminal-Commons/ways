"""Tests for the rewrap tool. Each case writes a file to a temporary folder and runs the tool as a person would."""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "rewrap.py")

WORDS = " ".join("word%02d" % n for n in range(40))  # 40 words of 6 characters: 279 characters


class Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "f.md")

    def run_on(self, text, *args):
        """Write text, run the tool; returns (exit code, new text, stderr)."""
        with open(self.path, "wb") as handle:
            handle.write(text.encode("utf-8"))
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, self.path, *args], capture_output=True)
        with open(self.path, "rb") as handle:
            new = handle.read().decode("utf-8")
        return done.returncode, new, done.stderr.decode("utf-8")


NL = chr(10)


def widest(text):
    return max(len(line) for line in text.split("\n"))


class Wrapping(Case):
    def test_a_bullet_is_wrapped_with_its_marker_and_a_hanging_indent(self):
        code, new, _ = self.run_on("# H\n\n- " + WORDS + "\n- next\n", "--line", "3")
        lines = new.split("\n")
        self.assertEqual(code, 0)
        self.assertTrue(lines[2].startswith("- word00 word01"))
        self.assertTrue(all(line.startswith("  word") for line in lines[3:5]))
        self.assertLessEqual(widest(new), 120)
        self.assertEqual(lines[-2:], ["- next", ""])
        self.assertEqual(" ".join(line.strip().lstrip("- ") for line in lines[2:-2]), WORDS)

    def test_a_numbered_item_continues_under_its_text(self):
        code, new, _ = self.run_on("1. " + WORDS + "\n2. two\n", "--start", "1. word00")
        self.assertEqual(code, 0)
        self.assertTrue(new.split("\n")[1].startswith("   word"))
        self.assertTrue(new.endswith("2. two\n"))

    def test_a_nested_item_keeps_its_indent(self):
        text = "- top\n  - " + WORDS + "\n- last\n"
        code, new, _ = self.run_on(text, "--line", "2")
        lines = new.split("\n")
        self.assertEqual(code, 0)
        self.assertEqual(lines[0], "- top")
        self.assertTrue(lines[1].startswith("  - word00"))
        self.assertTrue(lines[2].startswith("    word"))
        self.assertLessEqual(widest(new), 120)

    def test_a_paragraph_is_joined_and_wrapped(self):
        short = "\n".join(["short line"] * 30)
        code, new, _ = self.run_on("para\n\n" + short + "\n\nafter\n", "--line", "3")
        self.assertEqual(code, 0)
        self.assertLessEqual(widest(new), 120)
        self.assertEqual(new.split("\n")[0:2], ["para", ""])
        self.assertTrue(new.endswith("\n\nafter\n"))
        self.assertEqual(" ".join(new.split("\n")[2:-3]), " ".join(["short line"] * 30))

    def test_a_line_in_the_middle_of_an_item_finds_the_item(self):
        text = "- first\n  second\n  third\n- other\n"
        code, new, _ = self.run_on(text, "--line", "3")
        self.assertEqual((code, new), (0, "- first second third\n- other\n"))

    def test_nothing_else_in_the_file_changes(self):
        before = "# T\n\n```\n" + WORDS + "\n```\n\n"
        after = "\n\n| a | b |\n|---|---|\n\ntail  \n"
        code, new, _ = self.run_on(before + "- " + WORDS + after, "--start", "- word00")
        self.assertEqual(code, 0)
        self.assertTrue(new.startswith(before))
        self.assertTrue(new.endswith(after))

    def test_a_file_with_no_final_newline_and_non_ascii_text(self):
        code, new, _ = self.run_on("- café " + WORDS, "--line", "1")
        self.assertEqual(code, 0)
        self.assertTrue(new.startswith("- café word00"))
        self.assertFalse(new.endswith("\n"))

    def test_an_item_already_wrapped_is_left_as_it_is(self):
        code, once, _ = self.run_on("- " + WORDS + "\n", "--line", "1")
        code2, twice, _ = self.run_on(once, "--line", "1")
        self.assertEqual((code, code2, once), (0, 0, twice))


class Atoms(Case):
    def long_text(self, atom):
        """Text in which the atom starts just before column 120, so a break inside it would be tempting."""
        lead = " ".join("w%02d" % n for n in range(27))  # 107 characters
        return "- " + lead + " " + atom + " tail\n"

    def test_a_code_span_with_spaces_is_not_broken(self):
        atom = "`one two three four five`"
        code, new, _ = self.run_on(self.long_text(atom), "--line", "1")
        self.assertEqual(code, 0)
        self.assertIn(atom, new)
        self.assertLessEqual(widest(new), 120)

    def test_text_is_only_filled_not_lost_with_several_spans_and_a_double_backtick_span(self):
        text = "- " + ("one `a b` two ``c ` d`` three [x y](u) four " * 8).strip() + NL
        code, new, _ = self.run_on(text, "--line", "1")
        self.assertEqual(code, 0)
        self.assertLessEqual(widest(new), 120)
        self.assertEqual(" ".join(new.split()), " ".join(text.split()))
        for line in new.split(NL):
            self.assertEqual(line.count("["), line.count("]"), line)
        self.assertEqual(new.count("`a b`"), 8)
        self.assertEqual(new.count("``c ` d``"), 8)
        self.assertEqual(new.count("[x y](u)"), 8)
        self.assertTrue(all(len(line) > 90 for line in new.split(NL)[:-2]))

    def test_a_link_with_spaces_in_its_text_is_not_broken(self):
        atom = "[a link with words](../a/long/path.md)"
        code, new, _ = self.run_on(self.long_text(atom), "--line", "1")
        self.assertEqual(code, 0)
        self.assertIn(atom, new)

    def test_punctuation_stays_with_its_atom(self):
        atom = "`a b c`,"
        code, new, _ = self.run_on(self.long_text(atom), "--line", "1")
        self.assertIn(atom, new)

    def test_a_word_longer_than_the_width_stands_alone(self):
        word = "x" * 130
        code, new, _ = self.run_on("- a " + word + " b\n", "--line", "1")
        self.assertEqual(code, 0)
        self.assertEqual(new, "- a\n  " + word + "\n  b\n")


class Finding(Case):
    def test_start_must_match_exactly_one_line(self):
        text = "- same one\n- same two\n"
        code, new, err = self.run_on(text, "--start", "same")
        self.assertEqual((code, new), (2, text))
        self.assertIn("2 lines", err)
        self.assertEqual(self.run_on(text, "--start", "nothing")[0], 2)

    def test_start_matches_with_or_without_the_marker(self):
        text = "- alpha " + WORDS + "\n- beta\n"
        self.assertEqual(self.run_on(text, "--start", "- alpha")[0], 0)
        self.assertEqual(self.run_on(text, "--start", "alpha")[0], 0)

    def test_start_does_not_match_inside_a_fence(self):
        text = "```\n- hidden\n```\n- hidden\n"
        self.assertEqual(self.run_on(text, "--start", "- hidden")[0], 0)

    def test_blank_heading_fence_and_missing_lines_are_refused(self):
        text = "# Head\n\n```\ncode\n```\n- x\n"
        for number in ("1", "2", "3", "4", "99"):
            code, new, _ = self.run_on(text, "--line", number)
            self.assertEqual((code, new), (2, text))

    def test_one_of_line_or_start_is_required(self):
        self.assertEqual(self.run_on("- x\n")[0], 2)


class Ends(Case):
    def test_a_sibling_a_blank_line_a_heading_and_a_fence_end_it(self):
        for after in ("- sibling\n", "\nmore\n", "## Head\n", "```\ncode\n```\n"):
            text = "- " + WORDS + "\n" + after
            code, new, _ = self.run_on(text, "--line", "1")
            self.assertEqual(code, 0)
            self.assertTrue(new.endswith(after), after)

    def test_a_lesser_indent_sibling_ends_a_nested_item(self):
        text = "- top\n  - " + WORDS + "\n- sibling\n"
        code, new, _ = self.run_on(text, "--line", "2")
        self.assertTrue(new.endswith("\n- sibling\n"))

    def test_a_nested_item_below_ends_the_item(self):
        text = "- " + WORDS + "\n  - child\n"
        code, new, _ = self.run_on(text, "--line", "1")
        self.assertTrue(new.endswith("\n  - child\n"))

    def test_a_hard_break_a_table_row_and_crlf_are_refused(self):
        for text in ("- a  \n  b\n", "| a | b |\n", "- a\r\n  b\r\n"):
            code, new, _ = self.run_on(text, "--line", "1")
            self.assertEqual((code, new), (2, text))


class Itself(Case):
    def test_the_tools_own_files_pass_the_prose_check(self):
        check = os.path.join(HERE, "..", "prose-check", "prose_check.py")
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", check, HERE], capture_output=True)
        self.assertEqual(done.returncode, 0, done.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
