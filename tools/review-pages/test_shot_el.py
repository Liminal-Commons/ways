"""Tests for shot_el.py with a stand-in for playwright: no browser is started. The tests check that one fixed profile
folder is used and that the context is closed whether the run succeeds or fails."""

import contextlib
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import shot_el  # noqa: E402


class FakeLocator:
    def __init__(self, fail):
        self.fail = fail

    def screenshot(self, path):
        if self.fail:
            raise RuntimeError("no such element")


class FakePage:
    def __init__(self, fail):
        self.fail = fail
        self.visited = None

    def goto(self, url):
        self.visited = url

    def wait_for_timeout(self, ms):
        pass

    def locator(self, selector):
        return FakeLocator(self.fail)


class FakeContext:
    def __init__(self, fail):
        self.pages = []
        self.fail = fail
        self.closed = 0

    def new_page(self):
        return FakePage(self.fail)

    def close(self):
        self.closed += 1


class FakeChromium:
    def __init__(self, fail):
        self.fail = fail
        self.calls = []
        self.context = None

    def launch_persistent_context(self, profile, **kwargs):
        self.calls.append((profile, kwargs))
        self.context = FakeContext(self.fail)
        return self.context


def fake_playwright(fail=False):
    chromium = FakeChromium(fail)

    @contextlib.contextmanager
    def sync_playwright():
        yield type("P", (), {"chromium": chromium})

    return sync_playwright, chromium


class ShotEl(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = self._tmp.name

    def test_the_default_profile_is_one_fixed_folder_in_temp(self):
        self.assertEqual(shot_el.DEFAULT_PROFILE, Path(tempfile.gettempdir()) / "ways-review-pages-browser")

    def test_a_run_uses_the_given_profile_and_closes_the_context(self):
        sync, chromium = fake_playwright()
        profile = os.path.join(self.dir, "p")
        shot_el.shoot("page.html", "pre", "out.png", profile, sync)
        self.assertEqual([call[0] for call in chromium.calls], [profile])
        self.assertTrue(os.path.isdir(profile))
        self.assertEqual(chromium.context.closed, 1)

    def test_a_failed_run_closes_the_context_too(self):
        sync, chromium = fake_playwright(fail=True)
        with self.assertRaises(RuntimeError):
            shot_el.shoot("page.html", "pre", "out.png", os.path.join(self.dir, "p"), sync)
        self.assertEqual(chromium.context.closed, 1)

    def test_the_browser_is_started_persistent_and_headless(self):
        sync, chromium = fake_playwright()
        shot_el.shoot("page.html", "pre", "out.png", os.path.join(self.dir, "p"), sync)
        kwargs = chromium.calls[0][1]
        self.assertEqual((kwargs["channel"], kwargs["headless"]), ("chrome", True))

    def test_the_file_does_not_start_a_browser_by_any_other_route(self):
        with open(os.path.join(HERE, "shot_el.py"), encoding="utf-8") as handle:
            source = handle.read()
        self.assertNotIn(".launch(", source)
        self.assertNotIn("new_page()\n    pg.goto", source)


if __name__ == "__main__":
    unittest.main()
