"""Tests for the costs tools and the ledger refit, on made-up records and configs only (no real transcript is read)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import refit_ledger  # noqa: E402
import session_costs  # noqa: E402

CONFIG = """
[processes]
checks = 'pytest'
builds = 'make'

[prices."claude-opus-5-5"]
input = 4.0
output = 20.0
cache_read = 0.2
"""

OLD_HEADER = ("piece\tfrom_utc\tto_utc\trung\tmodels\tclaude_working_min\tchecks_min\tagents\tapi_usd\this_messages\t"
              "words_to_him\testimate\tgave")
NEW_HEADER = OLD_HEADER.replace("claude_working_min", "agent_working_min").replace(
    "his_messages", "person_messages").replace("words_to_him", "words_to_person")


def assistant(t, mid, model="claude-opus-5-5", out=1000, text="hello there"):
    return {"type": "assistant", "timestamp": t, "requestId": mid,
            "message": {"id": mid, "model": model, "content": [{"type": "text", "text": text}],
                        "usage": {"input_tokens": 1000, "output_tokens": out, "cache_read_input_tokens": 10000,
                                  "cache_creation": {"ephemeral_5m_input_tokens": 2000,
                                                     "ephemeral_1h_input_tokens": 1000}}}}


def person(t, text):
    return {"type": "user", "timestamp": t, "origin": {"kind": "human"}, "message": {"role": "user", "content": text}}


class Fixture(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = self._tmp.name

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        return path

    def config(self, text=CONFIG):
        return self.write("costs.toml", text)

    def session(self, records, name="s1.jsonl"):
        return self.write(name, "".join(json.dumps(r) + "\n" for r in records))

    def run_tool(self, *args):
        done = subprocess.run([sys.executable, "-X", "utf8", "-I", os.path.join(HERE, "session_costs.py"), *args],
                              capture_output=True)
        return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")


class PriceTests(Fixture):
    def test_a_known_model_is_priced_from_the_config(self):
        cfg = session_costs.Config(self.config())
        call = {"model": "claude-opus-5-5", "input": 1_000_000, "cache_write_5m": 1_000_000,
                "cache_write_1h": 1_000_000, "cache_read": 1_000_000, "output": 1_000_000, "web_searches": 2}
        cost, toks = session_costs.price(call, cfg.prices())
        self.assertAlmostEqual(cost, 4 + 5 + 8 + 0.2 + 20 + 0.02)
        self.assertEqual(toks["cache_write"], 2_000_000)

    def test_an_unknown_model_is_refused_by_name_not_priced_as_opus(self):
        done = self.run_tool("--config", self.config(), self.session([
            person("2026-12-15T10:00:00Z", "go"),
            assistant("2026-12-15T10:00:05Z", "m1", model="claude-newest-9")]), os.path.join(self.tmp, "o.json"))
        self.assertNotEqual(done[0], 0)
        self.assertIn("no price for the model claude-newest-9", done[2])

    def test_a_config_without_prices_is_refused(self):
        with self.assertRaises(SystemExit) as stop:
            session_costs.Config(self.config("[processes]\nchecks='a'\nbuilds='b'\n")).prices()
        self.assertIn("no [prices", str(stop.exception))

    def test_a_price_that_is_not_a_number_is_refused(self):
        bad = CONFIG.replace("output = 20.0", "output = 'lots'")
        with self.assertRaises(SystemExit) as stop:
            session_costs.Config(self.config(bad)).prices()
        self.assertIn("output must be a number", str(stop.exception))


class NeutralKeysTests(Fixture):
    def test_the_window_and_episodes_use_the_neutral_names(self):
        sess = self.session([
            person("2026-12-15T10:00:00Z", "start please"),
            assistant("2026-12-15T10:00:30Z", "m1", text="one two three"),
            person("2026-12-15T10:05:00Z", "next"),
            assistant("2026-12-15T10:05:30Z", "m2", text="four five"),
        ])
        out = os.path.join(self.tmp, "o.json")
        code, so, se = self.run_tool("--config", self.config(), sess, out, "2026-12-15T09:00:00Z",
                                     "2026-12-15T11:00:00Z")
        self.assertEqual(code, 0, se)
        data = json.load(open(out, encoding="utf-8"))
        self.assertEqual(data["window"]["person_messages"], 2)
        self.assertEqual(data["window"]["words_to_person"], 5)
        self.assertIn("agent_working_s", data["window"])
        self.assertIn("agent_working_s", data)
        ep = data["episodes"][0]
        for key in ("person_words", "person_word_count", "words_to_person", "agent_working_s", "agent_last_word",
                    "person_next_after_s"):
            self.assertIn(key, ep)
        text = json.dumps(data)
        for old in ("his_", "claude_working", "claude_words", "words_to_him"):
            self.assertNotIn(old, text)
        self.assertIn("messages from the person 2", so)
        self.assertIn("claude-opus-5-5", data["prices_per_million"])


class WeekTests(Fixture):
    def test_week_sums_a_folder_with_the_config_prices_and_counts_words(self):
        import week
        self.session([person("2026-12-15T10:00:00Z", "go"), assistant("2026-12-15T10:00:30Z", "m1", text="a b c"),
                      assistant("2026-12-14T10:00:30Z", "m0", text="too old")])
        cost, calls, said = week.week(__import__("pathlib").Path(self.tmp), "2026-12-15T00:00:00",
                                      session_costs.Config(self.config()).prices(), words=True)
        self.assertEqual((calls, said), (1, 3))
        self.assertAlmostEqual(cost, (1000 * 4 + 2000 * 4 * 1.25 + 1000 * 4 * 2 + 10000 * 0.2 + 1000 * 20) / 1e6)


class RefitTests(Fixture):
    def ledger(self, header=OLD_HEADER, eol="\n"):
        rows = ["a piece\t1\t2\r\t3", "another\t4\t5"]
        return self.write("ledger.tsv", header + eol + eol.join(rows) + eol)

    def test_the_header_is_refit_and_the_rows_are_unchanged(self):
        path = self.ledger()
        before = open(path, "rb").read()
        self.assertEqual(refit_ledger.main([path]), 0)
        after = open(path, "rb").read()
        self.assertEqual(after.split(b"\n", 1)[0].decode(), NEW_HEADER)
        self.assertEqual(after.split(b"\n", 1)[1], before.split(b"\n", 1)[1])

    def test_crlf_endings_are_kept(self):
        path = self.ledger(eol="\r\n")
        refit_ledger.main([path])
        self.assertTrue(open(path, "rb").read().startswith(NEW_HEADER.encode() + b"\r\n"))

    def test_a_ledger_already_refit_is_left_alone(self):
        path = self.ledger(NEW_HEADER)
        before = open(path, "rb").read()
        self.assertEqual(refit_ledger.main([path]), 0)
        self.assertEqual(open(path, "rb").read(), before)

    def test_a_file_that_is_not_a_ledger_is_refused_and_unchanged(self):
        for text in ("name\tvalue\n1\t2\n", "piece\tclaude_working_min\n1\t2\n", "\xff\xfe binary"):
            path = self.write("x.tsv", text)
            before = open(path, "rb").read()
            self.assertEqual(refit_ledger.main([path]), 2)
            self.assertEqual(open(path, "rb").read(), before)

    def test_a_missing_file_is_refused(self):
        self.assertEqual(refit_ledger.main([os.path.join(self.tmp, "none.tsv")]), 2)


if __name__ == "__main__":
    unittest.main()
