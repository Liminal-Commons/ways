"""Tests for the rules builder, on fixtures only: a small ways repository with a tag, a node repository with a pin and
a source, and a target and a log, all in a temporary folder that is removed."""

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "build_rules.py")
sys.path.insert(0, HERE)
import build_rules  # noqa: E402

DOC = """# Fixture

## Keep it small

- *When:* always
- *Answer:*
  1. First step.
     More of the first step.
  2. Second step.
- *Why:* small things are read.
  A second line of the reason.
- *Held by:* nothing

## One line

- *Answer:* Do the one thing.
- *Why:* because.

## Names a tool

- *Answer:* Run it with Docker only.
- *Why:* ok

## Twice

- *Answer:* a

## Twice

- *Answer:* b

## Bare

- *When:* always
"""

SOURCE = """# A node's rules

Own text, which may name Windows and Docker.

1. {{way: fixture.md | Keep it small}}
   Own how: the node's path is C:\\x.
   {{why: fixture.md | Keep it small}}
2. {{way: fixture.md | One line}}

{{way: fixture.md | One line}}
- {{why: fixture.md | One line}}
"""


def run(*args):
    """Run the tool in this process (a process each is slow here); returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = build_rules.main(list(args))
    return code, out.getvalue(), err.getvalue()


GIT_ENV = dict(
    os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@t.test", GIT_COMMITTER_NAME="T",
    GIT_COMMITTER_EMAIL="t@t.test", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
)
TEMPLATE = {}


def template():
    """The fixture repositories, made once in a temporary folder and copied for each test (git is slow here)."""
    if not TEMPLATE:
        root = tempfile.mkdtemp(prefix="build-rules-template-")
        unittest.addModuleCleanup(shutil.rmtree, root, True)
        TEMPLATE["root"] = root
        fixture = Fixture("setUp")
        fixture.env = GIT_ENV
        fixture.ways = os.path.join(root, "ways")
        fixture.node = os.path.join(root, "node")
        fixture.make_repo(fixture.ways, {"ways/fixture.md": DOC})
        fixture.git(fixture.ways, "tag", "v1")
        TEMPLATE["pin"] = fixture.git(fixture.ways, "rev-parse", "HEAD").strip()
        fixture.make_repo(fixture.node, {"rules.src.md": SOURCE, "ways.pin": f"tag: v1\ncommit: {TEMPLATE['pin']}\n"})
    return TEMPLATE


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="build-rules-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.env = GIT_ENV
        made = template()
        self.ways = os.path.join(self.tmp, "ways")
        self.node = os.path.join(self.tmp, "node")
        shutil.copytree(os.path.join(made["root"], "ways"), self.ways)
        shutil.copytree(os.path.join(made["root"], "node"), self.node)
        self.pin_commit = made["pin"]
        self.commons = os.path.join(self.tmp, "commons")
        self.backups = os.path.join(self.tmp, "backups")
        os.makedirs(self.commons)
        self.target = os.path.join(self.commons, "AGENTS.md")
        self.log = os.path.join(self.commons, "changes.log")
        with open(self.log, "w", encoding="utf-8", newline="") as handle:
            handle.write("# header\n")

    def git(self, repo, *args):
        done = subprocess.run(["git", "-C", repo, *args], capture_output=True, env=self.env)
        self.assertEqual(done.returncode, 0, done.stderr.decode())
        return done.stdout.decode()

    def make_repo(self, path, files):
        os.makedirs(path)
        self.git(path, "init", "-q")
        self.commit(path, files)

    def commit(self, path, files):
        for name, text in files.items():
            full = os.path.join(path, name)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "wb") as handle:
                handle.write(text.encode("utf-8"))
        self.git(path, "add", "-A")
        self.git(path, "commit", "-q", "-m", "x")

    def base(self, *more):
        return ["--node", self.node, "--source", "rules.src.md", "--ways", self.ways, *more]

    def build(self, out=None):
        out = out or os.path.join(self.tmp, "built.md")
        code, so, se = run("build", *self.base("--out", out))
        return code, so, se, out

    def read(self, path):
        with open(path, "rb") as handle:
            return handle.read().decode("utf-8")

    def deploy(self, *more):
        return run("deploy", *self.base("--target", self.target, "--log", self.log, "--who", "Claude (Test's session)",
                                        *more))


class ProcessTests(unittest.TestCase):
    def test_exit_code_of_a_real_process(self):
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", SCRIPT, "check", "none.md"], capture_output=True)
        self.assertEqual(done.returncode, 2)


class BuildTests(Fixture):
    def test_build_header_and_expansion(self):
        code, _, se, out = self.build()
        self.assertEqual(code, 0, se)
        text = self.read(out)
        first, _, body = text.partition("\n")
        self.assertRegex(first, r"^<!-- Built by build_rules.py from ways v1 \(%s\) and the node's [0-9a-f]{7}\. "
                                r"Not to be edited: change the source, then deploy\. body sha256: [0-9a-f]{64} -->$"
                         % self.pin_commit[:7])
        self.assertIn("Own text, which may name Windows and Docker.", body)
        # an include inside a numbered list, over an Answer that is a numbered list
        self.assertIn("1. **Keep it small**\n   1. First step.\n      More of the first step.\n"
                      "   2. Second step.\n", body)
        self.assertIn("   Own how: the node's path is C:\\x.\n", body)
        self.assertIn("   *Why:* small things are read.\n   A second line of the reason.\n", body)
        self.assertIn("2. **One line**\n   Do the one thing.\n", body)
        self.assertIn("\n**One line**\nDo the one thing.\n", body)
        self.assertIn("\n- *Why:* because.\n", body)
        self.assertTrue(text.endswith("\n") and not text.endswith("\n\n"))

    def test_pin_tag_must_name_the_commit(self):
        self.commit(self.ways, {"ways/other.md": "# x\n"})
        self.git(self.ways, "tag", "-f", "v1")
        code, _, se, _ = self.build()
        self.assertEqual(code, 1)
        self.assertIn("not the pinned commit", se)

    def test_missing_tag_missing_pin_short_commit(self):
        self.commit(self.node, {"ways.pin": f"tag: nope\ncommit: {self.pin_commit}\n"})
        code, _, se, _ = self.build()
        self.assertEqual((code, "no tag nope" in se), (1, True))
        self.commit(self.node, {"ways.pin": f"tag: v1\ncommit: {self.pin_commit[:7]}\n"})
        code, _, se, _ = self.build()
        self.assertEqual((code, "40-character" in se), (1, True))
        self.git(self.node, "rm", "-q", "ways.pin")
        self.git(self.node, "commit", "-q", "-m", "rm")
        code, _, se, _ = self.build()
        self.assertEqual((code, "no committed ways.pin" in se), (1, True))

    def test_missing_doc_heading_field_and_twice(self):
        cases = [
            ("{{way: nodoc.md | X}}", "no doc ways/nodoc.md"),
            ("{{way: fixture.md | Nope}}", "has no heading: Nope"),
            ("{{why: fixture.md | Bare}}", "no Why field"),
            ("{{way: fixture.md | Twice}}", "holds the heading twice"),
            ("see {{way: fixture.md | One line}} here", "must stand alone"),
        ]
        for line, message in cases:
            self.commit(self.node, {"rules.src.md": line + "\n"})
            code, _, se, _ = self.build()
            self.assertEqual(code, 1, line)
            self.assertIn(message, se, line)

    def test_name_test_refuses_included_text_only(self):
        self.commit(self.node, {"rules.src.md": "{{way: fixture.md | Names a tool}}\n"})
        code, _, se, _ = self.build()
        self.assertEqual(code, 1)
        self.assertIn("name test", se)
        self.assertIn("'Docker'", se)
        self.commit(self.node, {"rules.src.md": "{{why: fixture.md | Names a tool}}\nDocker is fine here.\n"})
        code, _, se, _ = self.build()
        self.assertEqual(code, 0, se)

    def test_names_are_whole_words(self):
        self.assertTrue(build_rules.NAME_TEST.search("use PIP now"))
        self.assertTrue(build_rules.NAME_TEST.search("on hyper-v hosts"))
        self.assertFalse(build_rules.NAME_TEST.search("a pipeline, a uvula, a dockerfile"))

    def test_source_must_be_committed(self):
        code, _, se = run("build", "--node", self.node, "--source", "nope.md", "--ways", self.ways,
                          "--out", os.path.join(self.tmp, "o.md"))
        self.assertEqual(code, 1)
        self.assertIn("no committed source", se)

    def test_usage_error_is_2(self):
        self.assertEqual(run("build")[0], 2)
        self.assertEqual(run()[0], 2)


class CheckHelpers(Fixture):
    def built(self):
        _, _, _, out = self.build()
        return out

    def record(self, entries, name="installed_plugins.json"):
        """A fixture record of installed plugins, so a test never reads the real one; returns its path."""
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump({"version": 2, "plugins": entries}, handle)
        return path

    def at(self, project, sha):
        return {"scope": "project", "projectPath": project, "gitCommitSha": sha, "version": "1"}

    def check(self, path, *more, plugins=None):
        plugins = plugins or self.record({"ways@liminal-commons": [self.at("E:\\work\\site", self.pin_commit)]})
        return run("check", path, *self.base("--plugins", plugins, *more))


class CheckTests(CheckHelpers):
    def test_up_to_date(self):
        self.assertEqual(self.check(self.built())[0], 0)

    def test_hand_edit_is_3(self):
        out = self.built()
        with open(out, "ab") as handle:
            handle.write(b"an edit\n")
        code, _, se = self.check(out)
        self.assertEqual(code, 3)
        self.assertIn("edited by hand", se)

    def test_stale_is_4_not_3(self):
        out = self.built()
        self.commit(self.node, {"rules.src.md": SOURCE + "A new line.\n"})
        code, _, se = self.check(out)
        self.assertEqual(code, 4)
        self.assertIn("stale", se)
        self.assertNotIn("edited by hand", se)

    def test_headerless_file_is_3(self):
        path = os.path.join(self.tmp, "plain.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("plain\n")
        self.assertEqual(self.check(path)[0], 3)

    def test_size_limits_are_5(self):
        out = self.built()
        code, _, se = self.check(out, "--max-bytes", "50")
        self.assertEqual(code, 5)
        self.assertIn("bytes", se)
        code, _, se = self.check(out, "--max-lines", "3")
        self.assertEqual(code, 5)
        self.assertIn("lines", se)
        self.assertEqual(self.check(out, "--max-lines", "300")[0], 0)

    def test_missing_file_is_2(self):
        self.assertEqual(self.check(os.path.join(self.tmp, "none.md"))[0], 2)


class ListingTests(CheckHelpers):
    OTHER = "1" * 40

    def listed(self, entries, **more):
        return self.check(self.built(), plugins=self.record(entries), **more)

    def test_a_project_at_the_pin_and_one_not(self):
        code, so, se = self.listed({"ways@liminal-commons": [
            self.at("E:\\work\\site", self.pin_commit), self.at("C:\\other", self.OTHER)]})
        self.assertEqual(code, 0, se)
        self.assertIn(f"E:\\work\\site: ways {self.pin_commit[:7]}, at the pin", so)
        self.assertIn("C:\\other: ways 1111111, NOT at the pin", so)

    def test_the_two_path_spellings_are_one_project(self):
        code, so, _ = self.listed({"ways@liminal-commons": [
            self.at("c:\\home\\shop", self.pin_commit), self.at("C:/Home/Shop/", self.OTHER),
            self.at("E:\\work\\site", self.pin_commit)]})
        self.assertEqual(code, 0)
        self.assertEqual(so.count("shop"), 1)
        self.assertIn(f"ways {self.pin_commit[:7]}, 1111111, NOT at the pin", so)
        self.assertEqual(so.count("site"), 1)

    def test_other_plugins_are_not_listed_and_a_user_install_is(self):
        code, so, _ = self.listed({
            "other@x": [self.at("C:\\o", self.OTHER)],
            "ways@liminal-commons": [{"scope": "user", "gitCommitSha": self.OTHER}]})
        self.assertEqual(code, 0)
        self.assertNotIn("C:\\o", so)
        self.assertIn("(user-wide install): ways 1111111, NOT at the pin", so)

    def test_no_project_is_said(self):
        code, so, _ = self.listed({"other@x": []})
        self.assertEqual(code, 0)
        self.assertIn("no project takes the ways plugin", so)

    def test_the_clone_at_the_pin(self):
        self.assertIn("is the pin\n", self.listed({})[1])

    def test_the_clone_ahead_of_the_pin_is_a_release_not_yet_taken_and_still_exit_0(self):
        self.commit(self.ways, {"ways/more.md": "# More\n"})
        code, so, _ = self.listed({})
        self.assertEqual(code, 0)
        self.assertIn("a release not yet taken", so)

    def test_the_listing_does_not_change_a_failing_exit_code(self):
        out = self.built()
        self.commit(self.node, {"rules.src.md": SOURCE + "A new line.\n"})
        code, so, _ = self.check(out, plugins=self.record({"ways@liminal-commons": [self.at("C:\\o", self.OTHER)]}))
        self.assertEqual(code, 4)
        self.assertIn("NOT at the pin", so)

    def test_an_unreadable_record_is_8(self):
        missing = os.path.join(self.tmp, "none.json")
        code, _, se = self.check(self.built(), plugins=missing)
        self.assertEqual(code, 8)
        self.assertIn("cannot read", se)

    def test_a_record_that_is_not_json_is_8(self):
        path = os.path.join(self.tmp, "bad.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        self.assertEqual(self.check(self.built(), plugins=path)[0], 8)

    def test_a_record_of_another_shape_is_8(self):
        for shape in ({"ways@x": {"scope": "project"}}, {"ways@x": [{"scope": "project", "gitCommitSha": "a" * 40}]},
                      {"ways@x": [{"projectPath": "C:\\p"}]}, {"ways@x": [5]}):
            with self.subTest(shape=shape):
                self.assertEqual(self.listed(shape)[0], 8)
        path = os.path.join(self.tmp, "list.json")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("[]")
        self.assertEqual(self.check(self.built(), plugins=path)[0], 8)

    def test_a_bad_record_does_not_hide_an_earlier_failure(self):
        out = self.built()
        self.commit(self.node, {"rules.src.md": SOURCE + "A new line.\n"})
        self.assertEqual(self.check(out, plugins=os.path.join(self.tmp, "none.json"))[0], 4)


class CloneTagTests(CheckHelpers):
    """A pin that is a tag of the ways' clone, for a harness with no pin of its own."""

    def tagged(self, *tags):
        args = []
        for t in tags:
            args += ["--clone-tag", t]
        return run("check", self.built(), *self.base(*args))

    def test_a_tag_at_the_pin_and_one_not_and_which_was_read(self):
        self.commit(self.ways, {"ways/more.md": "# More\n"})
        self.git(self.ways, "tag", "v2")
        code, so, se = self.tagged("v1", "v2")
        self.assertEqual(code, 0, se)
        self.assertIn("pin read from tags of the ways' clone", so)
        self.assertIn(f"tag v1: ways {self.pin_commit[:7]}, at the pin", so)
        self.assertIn("tag v2: ways", so)
        self.assertIn("NOT at the pin", so)

    def test_with_a_tag_and_no_plugins_the_plugin_record_is_not_read(self):
        code, so, _ = self.tagged("v1")
        self.assertEqual(code, 0)
        self.assertNotIn("installed plugins", so)

    def test_with_a_tag_and_plugins_both_are_read(self):
        record = self.record({"ways@liminal-commons": [self.at("E:\\work\\site", self.pin_commit)]})
        code, so, _ = run("check", self.built(), *self.base("--plugins", record, "--clone-tag", "v1"))
        self.assertEqual(code, 0)
        self.assertIn("installed plugins", so)
        self.assertIn("tag v1:", so)

    def test_a_tag_the_clone_lacks_is_9(self):
        code, _, se = self.tagged("nope")
        self.assertEqual(code, 9)
        self.assertIn("no tag nope", se)

    def test_the_plugin_record_is_the_default_and_says_so(self):
        code, so, _ = self.check(self.built())
        self.assertEqual(code, 0)
        self.assertIn("pin read from Claude Code's record of installed plugins", so)


class DeployTests(Fixture):
    def test_dry_run_writes_nothing_and_shows_a_diff(self):
        code, so, se = self.deploy()
        self.assertEqual(code, 0, se)
        self.assertIn("+++ ", so)
        self.assertIn("dry run", so)
        self.assertFalse(os.path.exists(self.target))
        self.assertEqual(self.read(self.log), "# header\n")

    def test_yes_writes_target_and_one_log_line(self):
        code, _, se = self.deploy("--yes")
        self.assertEqual(code, 0, se)
        self.assertEqual(run("check", self.target, *self.base())[0], 0)
        lines = self.read(self.log).splitlines()
        self.assertEqual(len(lines), 2)
        self.assertRegex(lines[1], r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z \| Claude \(Test's session\) \| deployed AGENTS\.md "
                                   r"built from ways v1 \(%s\) and the node's [0-9a-f]{7}, body [0-9a-f]{7}, "
                                   r"\d+ lines$" % self.pin_commit[:7])

    def test_a_second_deploy_over_its_own_file_needs_no_force(self):
        self.deploy("--yes")
        self.commit(self.node, {"rules.src.md": SOURCE + "More.\n"})
        code, so, se = self.deploy("--yes")
        self.assertEqual(code, 0, se)
        self.assertIn("+More.", so)
        self.assertEqual(len(self.read(self.log).splitlines()), 3)

    def test_dirty_node_is_6(self):
        with open(os.path.join(self.node, "rules.src.md"), "ab") as handle:
            handle.write(b"x\n")
        code, _, se = self.deploy("--yes")
        self.assertEqual(code, 6)
        self.assertFalse(os.path.exists(self.target))

    def test_hand_edited_target_is_refused_then_forced_with_backup(self):
        self.deploy("--yes")
        with open(self.target, "ab") as handle:
            handle.write(b"hand edit\n")
        before = self.read(self.target)
        self.commit(self.node, {"rules.src.md": SOURCE + "More.\n"})
        code, _, se = self.deploy("--yes")
        self.assertEqual(code, 7)
        self.assertEqual(self.read(self.target), before)
        code, _, se = self.deploy("--yes", "--force", "--backup-dir", self.backups)
        self.assertEqual(code, 0, se)
        saved = os.listdir(self.backups)
        self.assertEqual(len(saved), 1)
        self.assertEqual(self.read(os.path.join(self.backups, saved[0])), before)
        self.assertNotIn("hand edit", self.read(self.target))
        self.assertIn("the edited file saved to", self.read(self.log).splitlines()[-1])

    def test_the_hand_kept_file_before_the_first_deploy_counts_as_edited(self):
        with open(self.target, "w", encoding="utf-8") as handle:
            handle.write("# the old file\n")
        self.assertEqual(self.deploy("--yes")[0], 7)
        self.assertEqual(self.deploy("--yes", "--force", "--backup-dir", self.backups)[0], 0)

    def test_force_needs_a_backup_dir_outside_the_commons(self):
        self.assertEqual(self.deploy("--yes", "--force")[0], 2)
        self.assertEqual(self.deploy("--yes", "--force", "--backup-dir", os.path.join(self.commons, "bak"))[0], 2)

    def test_size_limit_refuses_before_writing(self):
        code, _, se = self.deploy("--yes", "--max-bytes", "50")
        self.assertEqual(code, 5)
        self.assertFalse(os.path.exists(self.target))

    def test_name_test_refuses_before_writing(self):
        self.commit(self.node, {"rules.src.md": "{{way: fixture.md | Names a tool}}\n"})
        self.assertEqual(self.deploy("--yes")[0], 1)
        self.assertFalse(os.path.exists(self.target))

    def test_log_must_exist(self):
        os.remove(self.log)
        self.assertEqual(self.deploy("--yes")[0], 2)
        self.assertFalse(os.path.exists(self.target))
        self.assertFalse(os.path.exists(self.log))


if __name__ == "__main__":
    unittest.main()
