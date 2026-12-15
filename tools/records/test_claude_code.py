"""Tests for Claude Code's reader, on made-up records."""

import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import claude_code  # noqa: E402


def rec(kind, t, **more):
    return dict({"type": kind, "timestamp": t}, **more)


class ReaderTests(unittest.TestCase):
    def test_model_calls_once_each_with_cache_writes_split(self):
        usage = {"input_tokens": 5, "output_tokens": 7, "cache_read_input_tokens": 9,
                 "cache_creation": {"ephemeral_5m_input_tokens": 2, "ephemeral_1h_input_tokens": 3}}
        msg = {"id": "m1", "model": "claude-opus-5-5", "usage": usage}
        calls = claude_code.model_calls([rec("assistant", "2026-12-15T10:00:00Z", message=msg),
                                         rec("assistant", "2026-12-15T10:00:01Z", message=msg)])
        self.assertEqual(len(calls), 1)
        self.assertEqual((calls[0]["cache_write_5m"], calls[0]["cache_write_1h"], calls[0]["output"]), (2, 3, 7))

    def test_a_flat_cache_write_count_is_five_minute_and_a_synthetic_model_is_no_call(self):
        flat = {"id": "m2", "model": "claude-opus-5-5", "usage": {"cache_creation_input_tokens": 4}}
        fake = {"id": "m3", "model": "<synthetic>", "usage": {"input_tokens": 1}}
        calls = claude_code.model_calls([rec("assistant", "2026-12-15T10:00:00Z", message=flat),
                                         rec("assistant", "2026-12-15T10:00:00Z", message=fake)])
        self.assertEqual([(c["cache_write_5m"], c["cache_write_1h"]) for c in calls], [(4, 0)])

    def test_person_text_skips_notices_and_tool_results(self):
        mk = lambda c, **m: rec("user", "2026-12-15T10:00:00Z", message={"content": c}, **m)  # noqa: E731
        self.assertEqual(claude_code.person_text(mk("hello")), "hello")
        self.assertIsNone(claude_code.person_text(mk("<system-reminder>x")))
        self.assertIsNone(claude_code.person_text(mk([{"type": "tool_result"}])))
        self.assertIsNone(claude_code.person_text(mk("hi", isMeta=True)))

    def test_read_records_skips_bad_lines_and_records_without_a_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "s.jsonl")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(rec("user", "2026-12-15T10:00:00Z")) + "\nnot json\n{\"type\": \"x\"}\n")
            self.assertEqual(len(claude_code.read_records(path)), 1)
            os.makedirs(os.path.join(tmp, "s", "subagents"))
            open(os.path.join(tmp, "s", "subagents", "agent-a.jsonl"), "w").close()
            self.assertEqual([os.path.basename(p) for p in claude_code.agent_files(path)], ["agent-a.jsonl"])


if __name__ == "__main__":
    unittest.main()
