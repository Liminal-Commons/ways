"""Tests for build2.stamp: the time in a page's stamp is read from the clock by the tool, never passed in."""

import datetime
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build2  # noqa: E402


class Stamp(unittest.TestCase):
    def test_the_time_given_and_who_built(self):
        now = datetime.datetime(2026, 12, 15, 2, 47, tzinfo=datetime.timezone.utc)
        self.assertEqual(build2.stamp("A session", now), "2026-12-15 02:47 UTC, by A session")

    def test_the_time_is_read_from_the_clock(self):
        before = datetime.datetime.now(datetime.timezone.utc).replace(second=0, microsecond=0)
        made = build2.stamp("A session")
        after = datetime.datetime.now(datetime.timezone.utc)
        at = datetime.datetime.strptime(made[:16], "%Y-%m-%d %H:%M").replace(tzinfo=datetime.timezone.utc)
        self.assertTrue(before <= at <= after, f"{made} is not between {before} and {after}")
        self.assertTrue(made.endswith(" UTC, by A session"), made)

    def test_who_built_is_escaped(self):
        now = datetime.datetime(2026, 12, 15, 2, 47, tzinfo=datetime.timezone.utc)
        self.assertEqual(build2.stamp("<b>A</b> & B", now), "2026-12-15 02:47 UTC, by &lt;b&gt;A&lt;/b&gt; &amp; B")


if __name__ == "__main__":
    unittest.main()
