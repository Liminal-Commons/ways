"""Tests for the message time. Each rule has a case that must be found and a case that must be skipped.

Transcripts are made up in a temporary folder; the test-only --transcripts option points the tool at it.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "message_time.py")
sys.path.insert(0, HERE)
import message_time  # noqa: E402


def run(*args, cwd=None, home=None):
    """Run the tool as a person would; returns (exit code, output lines, stderr)."""
    env = dict(os.environ)
    if home:
        env["USERPROFILE"] = env["HOME"] = home
    done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, *args], capture_output=True, cwd=cwd, env=env)
    return done.returncode, done.stdout.decode("utf-8").splitlines(), done.stderr.decode("utf-8")


def user(content, stamp="2026-12-09T05:34:10.123Z", **extra):
    return dict({"type": "user", "timestamp": stamp, "message": {"role": "user", "content": content}}, **extra)


class Case(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = self._tmp.name

    def transcript(self, name, records, folder=None, mtime=None):
        folder = folder or self.dir
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, name)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            for record in records:
                handle.write((record if isinstance(record, str) else json.dumps(record)) + "\n")
        if mtime:
            os.utime(path, (mtime, mtime))
        return path

    def find(self, phrase, *flags):
        return run(phrase, "--transcripts", self.dir, *flags)


class Finding(Case):
    def test_string_content(self):
        self.transcript("a.jsonl", [user("Please ship it today")])
        code, lines, _ = self.find("ship it")
        self.assertEqual((code, lines), (0, ["2026-12-09 05:34:10 UTC  Please ship it today"]))

    def test_list_content_with_text_parts(self):
        parts = [{"type": "text", "text": "first part"}, {"type": "text", "text": "ship it"}]
        self.transcript("a.jsonl", [user(parts)])
        self.assertEqual(self.find("ship it")[0], 0)

    def test_case_and_whitespace(self):
        self.transcript("a.jsonl", [user("Ship\n   IT   now")])
        self.assertEqual(self.find("  sHIP it ")[:2], (0, ["2026-12-09 05:34:10 UTC  Ship IT now"]))

    def test_none_found(self):
        self.transcript("a.jsonl", [user("hello")])
        self.assertEqual(self.find("ship it")[:2], (1, []))

    def test_first_70_characters_only(self):
        long = "x" * 100 + " ship it"
        self.transcript("a.jsonl", [user("ship it " + "y" * 200)])
        code, lines, _ = self.find("ship it")
        self.assertEqual(lines, ["2026-12-09 05:34:10 UTC  " + "ship it " + "y" * 62])
        self.assertEqual(len(lines[0]) - len("2026-12-09 05:34:10 UTC  "), 70)
        self.assertEqual(long.count("x"), 100)

    def test_time_is_converted_to_utc(self):
        self.transcript("a.jsonl", [user("ship it", stamp="2026-12-08T21:34:10-08:00")])
        self.assertEqual(self.find("ship it")[1], ["2026-12-09 05:34:10 UTC  ship it"])

    def test_oldest_first(self):
        self.transcript("a.jsonl", [user("ship it two", stamp="2026-12-09T06:00:00Z"),
                                    user("ship it one", stamp="2026-12-09T05:00:00Z")])
        self.assertEqual([line[-3:] for line in self.find("ship it")[1]], ["one", "two"])


class Skipping(Case):
    def test_each_kind_of_text_that_is_not_a_person(self):
        for start in ("<system-reminder>", "<task-notification>", "<local-command-stdout>", "<command-name>",
                      "[SYSTEM NOTIFICATION"):
            with self.subTest(start=start):
                self.transcript("a.jsonl", [user(start + " ship it")])
                self.assertEqual(self.find("ship it")[0], 1)

    def test_skip_is_by_part_in_a_list(self):
        parts = [{"type": "text", "text": "<system-reminder>ship it</system-reminder>"},
                 {"type": "text", "text": "hello"}]
        self.transcript("a.jsonl", [user(parts)])
        self.assertEqual(self.find("ship it")[0], 1)

    def test_tool_results(self):
        result = [{"type": "tool_result", "tool_use_id": "t", "content": "ship it"}]
        self.transcript("a.jsonl", [user(result)])
        self.assertEqual(self.find("ship it")[0], 1)

    def test_meta_and_compact_summary(self):
        self.transcript("a.jsonl", [user("ship it", isMeta=True), user("ship it", isCompactSummary=True)])
        self.assertEqual(self.find("ship it")[0], 1)

    def test_other_record_types(self):
        record = {"type": "assistant", "timestamp": "2026-12-09T05:00:00Z",
                  "message": {"role": "assistant", "content": [{"type": "text", "text": "ship it"}]}}
        self.transcript("a.jsonl", [record])
        self.assertEqual(self.find("ship it")[0], 1)

    def test_bad_lines_and_missing_stamps(self):
        record = user("ship it")
        del record["timestamp"]
        self.transcript("a.jsonl", ["not json", "[1, 2]", record, user("ship it", stamp="soon")])
        self.assertEqual(self.find("ship it")[:2], (1, []))


class Which(Case):
    def test_newest_transcript_only_unless_all(self):
        self.transcript("old.jsonl", [user("ship it old", stamp="2026-12-01T00:00:00Z")], mtime=1_000_000_000)
        self.transcript("new.jsonl", [user("ship it new", stamp="2026-12-09T00:00:00Z")], mtime=1_900_000_000)
        code, lines, _ = self.find("ship it")
        self.assertEqual([line[-3:] for line in lines], ["new"])
        code, lines, _ = self.find("ship it", "--all")
        self.assertEqual([line[-3:] for line in lines], ["old", "new"])


class Project(Case):
    def test_encoding(self):
        path = "E:\\code\\app"
        self.assertEqual(message_time.encode(path), "E--code-app")
        self.assertEqual(message_time.encode("/home/a/b"), "-home-a-b")

    def test_project_folder_found_without_regard_to_case(self):
        home = os.path.join(self.dir, "home")
        root = os.path.join(home, ".claude", "projects")
        project = os.path.join(self.dir, "code", "My.App")
        folder = os.path.join(root, message_time.encode(project, everything=True).upper())
        self.transcript("a.jsonl", [user("ship it")], folder=folder)
        self.transcript("a.jsonl", [user("ship it elsewhere")], folder=os.path.join(root, "other"))
        os.makedirs(project)
        code, lines, _ = run("ship it", "--project", project, home=home)
        self.assertEqual((code, lines), (0, ["2026-12-09 05:34:10 UTC  ship it"]))

    def test_project_defaults_to_the_current_folder(self):
        home = os.path.join(self.dir, "home")
        project = os.path.join(self.dir, "work")
        os.makedirs(project)
        folder = os.path.join(home, ".claude", "projects", message_time.encode(os.path.realpath(project)))
        self.transcript("a.jsonl", [user("ship it")], folder=folder)
        self.assertEqual(run("ship it", cwd=project, home=home)[0], 0)

    def test_no_transcripts_folder(self):
        home = os.path.join(self.dir, "home")
        os.makedirs(home)
        code, _, err = run("ship it", "--project", self.dir, home=home)
        self.assertEqual(code, 2)
        self.assertIn("no transcripts folder", err)


class Usage(Case):
    def test_no_phrase(self):
        self.assertEqual(run("--all")[0], 2)

    def test_empty_phrase(self):
        self.transcript("a.jsonl", [user("hello")])
        self.assertEqual(self.find("   ")[0], 2)

    def test_empty_transcripts_folder(self):
        self.assertEqual(self.find("ship it")[0], 2)

    def test_never_writes(self):
        path = self.transcript("a.jsonl", [user("ship it")])
        with open(path, "rb") as handle:
            before = handle.read()
        self.find("ship it")
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), before)
        self.assertEqual(os.listdir(self.dir), ["a.jsonl"])


if __name__ == "__main__":
    unittest.main()
