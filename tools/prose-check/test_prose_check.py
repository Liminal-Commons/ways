"""Tests for the prose check. Each check has a case that must be caught and a case that must pass.

Files are written to a temporary folder by the tests. Characters that the check finds are written as escapes, so this
file passes its own check.
"""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "prose_check.py")

EM = "\u2014"
EN = "\u2013"
CURLY = ["\u2018", "\u2019", "\u201c", "\u201d"]


def run(*args):
    """Run the tool as a person would; returns (exit code, output lines)."""
    done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, *args], capture_output=True)
    return done.returncode, done.stdout.decode("utf-8").splitlines(), done.stderr.decode("utf-8")


class Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = self._tmp.name

    def write(self, name, text, encoding="utf-8"):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(text if isinstance(text, bytes) else text.encode(encoding))
        return path

    def kinds(self, path, *flags):
        code, lines, _ = run(*flags, path)
        found = [line.split(": ")[1] for line in lines[:-1]]
        return code, found, lines


class MarkdownChecks(Case):
    def test_em_dash(self):
        code, kinds, lines = self.kinds(self.write("a.md", "one\ntwo " + EM + " three\n"))
        self.assertEqual((code, kinds), (1, ["em-dash"]))
        self.assertIn("a.md:2:5: em-dash:", lines[0])
        self.assertEqual(self.kinds(self.write("b.md", "two, three\n"))[0], 0)

    def test_en_dash(self):
        self.assertEqual(self.kinds(self.write("a.md", "1" + EN + "2\n"))[:2], (1, ["en-dash"]))
        self.assertEqual(self.kinds(self.write("b.md", "1-2\n"))[0], 0)

    def test_curly_quotes(self):
        for mark in CURLY:
            with self.subTest(mark=mark):
                self.assertEqual(self.kinds(self.write("a.md", "a " + mark + " b\n"))[:2], (1, ["curly-quote"]))
        self.assertEqual(self.kinds(self.write("b.md", "it's \"fine\"\n"))[0], 0)

    def test_carriage_return(self):
        self.assertEqual(self.kinds(self.write("a.md", "one\r\ntwo\r\n"))[:2], (1, ["carriage-return"] * 2))
        self.assertEqual(self.kinds(self.write("b.md", "one\ntwo\n"))[0], 0)

    def test_vertical_tab(self):
        code, kinds, lines = self.kinds(self.write("a.md", "C:\x0bault\n"))
        self.assertEqual((code, kinds), (1, ["vertical-tab"]))
        self.assertIn("\\v", lines[0])
        self.assertNotIn("\x0b", "".join(lines))
        self.assertEqual(self.kinds(self.write("b.md", "C:\\vault\n"))[0], 0)

    def test_control_characters(self):
        # What a lost backslash leaves: a written \20 or \a that reached Python as an escape (ways 72).
        for ch in ("\x10", "\x07", "\x0c", "\x7f"):
            with self.subTest(ch=hex(ord(ch))):
                code, kinds, lines = self.kinds(self.write("a.md", "C:" + ch + "x\n"))
                self.assertEqual((code, kinds), (1, ["control-char"]))
                self.assertIn("\\x%02x" % ord(ch), lines[0])
        self.assertEqual(self.kinds(self.write("c.txt", "bell\x07\n"))[:2], (1, ["control-char"]))
        self.assertEqual(self.kinds(self.write("d.txt", "a\tb\n"))[0], 0)

    def test_a_tab_in_markdown_outside_fences(self):
        # A written \t that reached Python as a tab, in prose (ways 72); a tab in fenced code may be meant.
        self.assertEqual(self.kinds(self.write("a.md", "C:\\Users\tmp\n"))[:2], (1, ["tab"]))
        self.assertEqual(self.kinds(self.write("b.md", "```\nall:\n\tmake\n```\n"))[0], 0)

    def test_long_line(self):
        code, kinds, lines = self.kinds(self.write("a.md", "x" * 121 + "\n"))
        self.assertEqual((code, kinds), (1, ["long-line"]))
        self.assertIn("a.md:1:121: long-line: 121 characters", lines[0])
        self.assertEqual(self.kinds(self.write("b.md", "x" * 120 + "\n"))[0], 0)

    def test_line_length_counts_characters_not_bytes_and_not_the_cr(self):
        self.assertEqual(self.kinds(self.write("a.md", "\u00e9" * 120 + "\n"))[0], 0)
        self.assertEqual(self.kinds(self.write("b.md", "x" * 120 + "\r\n"))[:2], (1, ["carriage-return"]))

    def test_fenced_code_skips_length_but_not_dashes_or_controls(self):
        fenced = "```\n" + "x" * 130 + "\n" + EM + "\nA\rB\n```\n"
        code, kinds, _ = self.kinds(self.write("a.md", fenced))
        self.assertEqual((code, kinds), (1, ["em-dash", "carriage-return"]))
        self.assertEqual(self.kinds(self.write("b.md", "```\n" + "x" * 130 + "\n```\n"))[0], 0)
        # After the fence closes, length is checked again.
        after = "~~~~\n" + "x" * 130 + "\n~~~~\n" + "y" * 130 + "\n"
        code, kinds, lines = self.kinds(self.write("c.md", after))
        self.assertEqual((code, kinds), (1, ["long-line"]))
        self.assertIn("c.md:4:", lines[0])

    def test_a_short_fence_does_not_close_a_longer_one(self):
        text = "````\n```\n" + "x" * 130 + "\n````\n"
        self.assertEqual(self.kinds(self.write("a.md", text))[0], 0)

    def test_other_text_file_is_checked_like_markdown(self):
        self.assertEqual(self.kinds(self.write("a.txt", "a " + EM + " b\n"))[:2], (1, ["em-dash"]))
        self.assertEqual(self.kinds(self.write("b.py", "x" * 121 + "\n"))[:2], (1, ["long-line"]))
        self.assertEqual(self.kinds(self.write("c.txt", "fine\n"))[0], 0)


class HtmlChecks(Case):
    def test_visible_dash_and_curly_quote(self):
        page = "<html><body><p>a " + EM + " b</p><p>" + CURLY[2] + "x</p></body></html>\n"
        self.assertEqual(self.kinds(self.write("a.html", page))[:2], (1, ["em-dash", "curly-quote"]))
        self.assertEqual(self.kinds(self.write("b.html", "<p>a, b</p>\n"))[0], 0)

    def test_entity_is_unescaped_before_checking(self):
        self.assertEqual(self.kinds(self.write("a.html", "<p>a &mdash; b &#8211; c</p>"))[:2],
                         (1, ["em-dash", "en-dash"]))
        self.assertEqual(self.kinds(self.write("b.html", "<p>a &amp; b &lt;</p>"))[0], 0)

    def test_scripts_styles_comments_and_tags_are_not_visible(self):
        page = ("<style>a { content: '" + EM + "'; }</style><script>var s = '" + EM + " ` **';</script>"
                "<!-- " + EM + " --><p title=\"" + EM + "\">ok</p>")
        self.assertEqual(self.kinds(self.write("a.html", page))[0], 0)

    def test_raw_markdown(self):
        cases = {
            "bold": "<p>a **b** c</p>",
            "backtick": "<p>a `b` c</p>",
            "link": "<p>[a](b)</p>",
            "heading": "<p>\n## Heading\n</p>",
            "emphasis": "<p>a *b* c</p>",
        }
        for name, page in cases.items():
            with self.subTest(name=name):
                code, kinds, _ = self.kinds(self.write(name + ".html", page))
                self.assertEqual(code, 1)
                self.assertEqual(set(kinds), {"raw-markdown"})

    def test_plain_text_is_not_raw_markdown(self):
        for page in ["<p>2 * 3 * 4</p>", "<p>item #3 and a # b</p>", "<p>f(x) and [a] (b)</p>", "<h2>Heading</h2>"]:
            with self.subTest(page=page):
                self.assertEqual(self.kinds(self.write("a.html", page))[0], 0)

    def test_html_lines_are_not_length_checked(self):
        self.assertEqual(self.kinds(self.write("a.html", "<p>" + "x" * 300 + "</p>"))[0], 0)

    def test_position_is_in_the_visible_text(self):
        _, _, lines = self.kinds(self.write("a.html", "<p>one</p><p>t " + EM + "</p>"))
        self.assertIn("a.html:4:3: em-dash:", lines[0])

    def test_carriage_return_in_html_text(self):
        self.assertEqual(self.kinds(self.write("a.html", "<p>a\rb</p>"))[:2], (1, ["carriage-return"]))


class QuoteListing(Case):
    def test_quotes_are_listed_across_line_breaks_without_failing(self):
        path = self.write("a.md", 'He said "go\nnow" and left; later "again".\n')
        code, lines = run("--quotes", path)[:2]
        self.assertEqual(code, 0)
        self.assertEqual(len(lines), 3)
        self.assertIn("a.md:1:9: quote: \"go now\"", lines[0])
        self.assertIn("a.md:2:", lines[1])
        self.assertIn("2 quotes listed", lines[2])

    def test_quotes_are_not_listed_without_the_flag(self):
        path = self.write("a.md", 'He said "go".\n')
        code, lines = run(path)[:2]
        self.assertEqual((code, len(lines)), (0, 1))
        self.assertNotIn("quote", lines[0])

    def test_quotes_alongside_a_finding_exit_one(self):
        code, lines = run("--quotes", self.write("a.md", '"x" ' + EM + "\n"))[:2]
        self.assertEqual(code, 1)
        self.assertEqual(len(lines), 3)

    def test_unpaired_quote_is_listed(self):
        code, lines = run("--quotes", self.write("a.md", 'one " two\n'))[:2]
        self.assertEqual(code, 0)
        self.assertIn("quote-unpaired", lines[0])

    def test_quotes_in_fenced_code_are_not_listed(self):
        code, lines = run("--quotes", self.write("a.md", '```\nx = "a"\n```\n'))[:2]
        self.assertEqual((code, len(lines)), (0, 1))
        self.assertIn("0 quotes listed", lines[0])

    def test_quotes_are_listed_for_md_only(self):
        self.write("a.html", '<p>say "go"</p>')
        txt = self.write("b.txt", 'say "go"\n')
        code, lines = run("--quotes", os.path.join(self.dir, "a.html"), txt)[:2]
        self.assertEqual((code, len(lines)), (0, 1))
        self.assertIn("0 quotes listed", lines[0])


class FutureStamp(Case):
    """The future-stamp rule, on the lines a staged commit adds. The clock is given by the hidden --now flag."""

    def setUp(self):
        super().setUp()
        env = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        self.env = dict(os.environ, **env)
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.org")
        self.git("config", "user.name", "t")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.dir, env=self.env, check=True, capture_output=True)

    def staged(self, text, now, name="n.md"):
        subprocess.run(["git", "rm", "-q", "-r", "--cached", "--ignore-unmatch", "."], cwd=self.dir, env=self.env)
        self.write(name, text)
        self.git("add", name)
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, "--staged", "--now", now],
                              cwd=self.dir, env=self.env, capture_output=True)
        return done.returncode, done.stdout.decode("utf-8").splitlines()

    def test_a_stamp_ahead_is_refused_and_named(self):
        code, lines = self.staged("one\nHis word, ~10:30 UTC.\n", "10:00")
        self.assertEqual(code, 1)
        self.assertEqual(lines[0], "n.md:2:11: future-stamp: ~10:30 is 30 minutes later than the clock (10:00 UTC)")
        self.assertEqual(lines[-1], "prose-check: 1 finding in the staged lines")

    def test_a_stamp_behind_passes(self):
        self.assertEqual(self.staged("At ~09:30 and ~10:00.\n", "10:00")[0], 0)

    def test_the_window_edges(self):
        self.assertEqual(self.staged("~11:00\n", "10:00")[0], 1)
        self.assertEqual(self.staged("~11:01\n", "10:00", "m.md")[0], 0)
        self.assertEqual(self.staged("~10:01\n", "10:00", "k.md")[0], 1)

    def test_a_stamp_past_midnight(self):
        code, lines = self.staged("~00:10\n", "23:50")
        self.assertEqual(code, 1)
        self.assertIn("20 minutes later", lines[0])
        self.assertEqual(self.staged("~23:50\n", "00:10", "m.md")[0], 0)

    def test_a_date_beside_gives_the_stamp_its_day(self):
        now = "2026-12-15T10:00"
        self.assertEqual(self.staged("His word of 14 December ~10:30.\n", now)[0], 0)
        self.assertEqual(self.staged("His word of 2026-12-14 ~10:30.\n", now, "m.md")[0], 0)
        self.assertEqual(self.staged("On December 14, 2026 at ~10:30.\n", now, "k.md")[0], 0)
        code, lines = self.staged("Today, 2026-12-15, ~10:30 UTC.\n", now, "j.md")
        self.assertEqual(code, 1)
        self.assertIn("~10:30 is 30 minutes later", lines[0])
        self.assertEqual(self.staged("15 December ~10:30\n", now, "i.md")[0], 1)

    def test_a_date_beside_is_counted_to_its_day_across_midnight(self):
        self.assertEqual(self.staged("2026-12-16 ~00:10\n", "2026-12-15T23:50")[0], 1)
        self.assertEqual(self.staged("2026-12-15 ~00:10\n", "2026-12-15T23:50", "m.md")[0], 0)

    def test_a_date_too_far_or_past_another_stamp_is_not_beside(self):
        now = "2026-12-15T10:00"
        self.assertEqual(self.staged("On 2026-12-14, and later in a long while, ~10:30\n", now)[0], 1)
        self.assertEqual(self.staged("2026-12-14 ~09:00 and ~10:30\n", now, "m.md")[0], 1)

    def test_a_file_a_script_makes_is_not_read_for_stamps(self):
        made = "// The set, made by make-set.ts from its holder. Not edited\n// by hand: run the script again.\n"
        self.assertEqual(self.staged(made + "affirmed ~10:30\n", "10:00", "s.ts")[0], 0)
        self.assertEqual(self.staged("Built by a tool; never edit this file by hand.\n~10:30\n", "10:00", "m.md")[0], 0)
        self.assertEqual(self.staged("// The set.\n// Edited by hand.\naffirmed ~10:30\n", "10:00", "k.ts")[0], 1)

    def test_only_added_lines_are_read(self):
        self.write("o.md", "old ~10:30\n")
        self.git("add", "o.md")
        self.git("commit", "-q", "-m", "x")
        self.write("o.md", "old ~10:30\nnew ~09:00\n")
        self.git("add", "o.md")
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, "--staged", "--now", "10:00"],
                              cwd=self.dir, env=self.env, capture_output=True)
        self.assertEqual(done.returncode, 0)

    def test_a_usage_error(self):
        self.assertEqual(run("--staged", self.dir)[0], 2)
        self.assertEqual(run()[0], 2)


class StagedEveryRule(Case):
    """--staged runs every rule on the added lines only, in a throwaway repository."""

    def setUp(self):
        super().setUp()
        env = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        self.env = dict(os.environ, **env)
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.org")
        self.git("config", "user.name", "t")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.dir, env=self.env, check=True, capture_output=True)

    def stage(self, name, content):
        self.write(name, content)
        self.git("add", name)

    def commit(self):
        self.git("commit", "-q", "-m", "x")

    def run_staged(self, cwd=None):
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, "--staged", "--now", "10:00"],
                              cwd=cwd or self.dir, env=self.env, capture_output=True)
        return done.returncode, done.stdout.decode("utf-8").splitlines()

    def test_every_rule_on_a_new_markdown_file(self):
        self.stage("a.md", "ok\nem " + EM + "\nq " + CURLY[0] + "\ncr\r\nvt\x0b\n" + "x" * 121 + "\nat ~10:30\n")
        code, lines = self.run_staged()
        kinds = [line.split(": ")[1] for line in lines[:-1]]
        self.assertEqual(code, 1)
        self.assertEqual(kinds, ["em-dash", "curly-quote", "carriage-return", "vertical-tab", "long-line",
                                 "future-stamp"])
        self.assertTrue(lines[0].startswith("a.md:2:4: em-dash: "))
        self.assertEqual(lines[-1], "prose-check: 6 findings in the staged lines")

    def test_control_characters_staged_in_any_text_file(self):
        self.stage("s.py", "path = 'C:\x10x'\n\tindented = 1\n")
        code, lines = self.run_staged()
        self.assertEqual(code, 1)
        self.assertEqual([line.split(": ")[1] for line in lines[:-1]], ["control-char"])
        self.stage("t.md", "C:\\Users\tmp\n")
        self.assertEqual([line.split(": ")[1] for line in self.run_staged()[1][:-1]], ["control-char", "tab"])

    def test_old_lines_are_never_findings(self):
        self.stage("o.md", "x" * 130 + "\nold " + EM + "\n")
        self.commit()
        self.stage("o.md", "x" * 130 + "\nold " + EM + "\nnew line\n")
        self.assertEqual(self.run_staged()[0], 0)
        self.stage("o.md", "x" * 130 + "\nold " + EM + "\nnew line\n" + "y" * 125 + "\n")
        code, lines = self.run_staged()
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].startswith("o.md:4:121: long-line: 125 characters"))

    def test_a_fence_is_read_from_the_whole_staged_file(self):
        self.stage("f.md", "```\ncode\n```\n")
        self.commit()
        self.stage("f.md", "```\ncode\n" + "z" * 130 + "\n```\n")
        self.assertEqual(self.run_staged()[0], 0)
        self.stage("f.md", "```\ncode\n```\n" + "z" * 130 + "\n")
        self.assertEqual(self.run_staged()[0], 1)
        # A dash inside a fence is still found.
        self.stage("f.md", "```\ncode " + EM + "\n```\n")
        self.assertEqual(self.run_staged()[0], 1)

    def test_other_text_files_have_no_line_length(self):
        self.stage("c.py", "# " + "x" * 130 + "\n")
        self.assertEqual(self.run_staged()[0], 0)
        self.stage("c.py", "# a " + EM + " b\n")
        code, lines = self.run_staged()
        self.assertEqual((code, lines[0].split(": ")[1]), (1, "em-dash"))
        self.stage("d.txt", "see ~10:30\n")
        self.assertEqual(self.run_staged()[0], 1)

    def test_binary_files_are_not_read(self):
        self.stage("b.bin", b"\x00\x01" + (EM + "\n").encode("utf-8") + b"~10:30\n")
        self.assertEqual(self.run_staged()[0], 0)

    def test_the_ignore_file(self):
        self.write(".prose-check-ignore", "# generated\n\n*.gen.md\nbuilt/*\n")
        self.git("add", ".prose-check-ignore")
        self.stage("x.gen.md", "bad " + EM + "\n")
        self.stage("sub/y.gen.md", "bad " + EM + "\n")
        self.stage("built/deep/p.md", "bad " + EM + "\n")
        self.assertEqual(self.run_staged()[0], 0)
        self.stage("keep.md", "bad " + EM + "\n")
        code, lines = self.run_staged()
        self.assertEqual((code, len(lines)), (1, 2))
        self.assertTrue(lines[0].startswith("keep.md:1:5: em-dash"))

    def test_without_an_ignore_file_nothing_is_ignored(self):
        self.stage("x.gen.md", "bad " + EM + "\n")
        self.assertEqual(self.run_staged()[0], 1)

    def test_paths_are_from_the_root_when_run_in_a_subfolder(self):
        self.stage("sub/s.md", "bad " + EM + "\n")
        code, lines = self.run_staged(cwd=os.path.join(self.dir, "sub"))
        self.assertEqual(code, 1)
        self.assertTrue(lines[0].startswith("sub/s.md:1:5: em-dash"))

    def test_a_deletion_and_a_clean_commit_pass(self):
        self.stage("g.md", "fine\n")
        self.commit()
        self.git("rm", "-q", "g.md")
        self.assertEqual(self.run_staged(), (0, ["prose-check: 0 findings in the staged lines"]))

    def test_outside_a_repository_exits_two(self):
        with tempfile.TemporaryDirectory() as bare:
            env = dict(self.env, GIT_CEILING_DIRECTORIES=os.path.dirname(bare))
            done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, "--staged"], cwd=bare, env=env,
                                  capture_output=True)
            self.assertEqual(done.returncode, 2)


class CommandLine(Case):
    def test_exit_codes_and_count_line(self):
        clean = self.write("clean.md", "fine\n")
        dirty = self.write("dirty.md", "a " + EM + " b\n")
        self.assertEqual(run(clean)[:2], (0, ["prose-check: 0 findings in 1 file checked"]))
        code, lines, _ = run(clean, dirty)
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "prose-check: 1 finding in 2 files checked")

    def test_usage_errors_exit_two(self):
        self.assertEqual(run()[0], 2)
        self.assertEqual(run("--quotes")[0], 2)
        self.assertEqual(run("--nonsense", self.write("a.md", "x\n"))[0], 2)
        code, lines, err = run(os.path.join(self.dir, "missing.md"))
        self.assertEqual((code, lines), (2, []))
        self.assertIn("no such file", err)

    def test_file_that_is_not_utf8_exits_two(self):
        code, _, err = run(self.write("a.md", b"caf\xe9\n"))
        self.assertEqual(code, 2)
        self.assertIn("a.md", err)

    def test_folder_walk(self):
        bad = "a " + EM + " b\n"
        self.write("top/in.md", bad)
        self.write("top/deep/in.html", "<p>" + bad + "</p>")
        self.write("top/notes.txt", bad)
        for skipped in (".git", ".venv", "node_modules"):
            self.write("top/%s/x.md" % skipped, bad)
            self.write("top/deep/%s/x.md" % skipped, bad)
        code, lines, _ = run(os.path.join(self.dir, "top"))
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "prose-check: 2 findings in 2 files checked")
        self.assertTrue(any("in.md:1:3" in line for line in lines))
        self.assertTrue(any("in.html" in line for line in lines))

    def test_empty_folder_passes(self):
        os.makedirs(os.path.join(self.dir, "empty"))
        self.assertEqual(run(os.path.join(self.dir, "empty"))[:2], (0, ["prose-check: 0 findings in 0 files checked"]))

    def test_output_is_plain_ascii_for_the_marked_characters(self):
        _, lines, _ = run(self.write("a.md", "a " + EM + " b " + CURLY[0] + "\n"))
        text = "\n".join(lines)
        for mark in [EM, EN] + CURLY:
            self.assertNotIn(mark, text)
        self.assertIn("<U+2014>", text)

    def test_the_tools_own_files_pass(self):
        code, lines, _ = run(os.path.join(HERE, "prose_check.py"), os.path.join(HERE, "test_prose_check.py"),
                             os.path.join(HERE, "README.md"))
        self.assertEqual((code, lines[-1]), (0, "prose-check: 0 findings in 3 files checked"))


if __name__ == "__main__":
    unittest.main()
