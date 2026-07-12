#!/usr/bin/env python3
"""Unit tests for contract_hook.py's strict-mode loop-breaker.

Focus: the retry-counter persist path must fail OPEN (allow, not deny) when
the counter file can't be written (e.g. an unwritable TMPDIR on a stranger's
machine) — never an infinite deny loop. Run directly:

    python3 skills/breakdown-to-decide/hook/test_contract_hook.py

Python 3.9-safe, stdlib-only (matches the hook itself).
"""
import contextlib
import importlib
import io
import json
import os
import sys
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contract_hook  # noqa: E402


GAPPY_INPUT = {
    "tool_name": "AskUserQuestion",
    "session_id": "test-session-oserror",
    "tool_input": {
        "questions": [
            {
                "header": "Pick one",
                "options": [{"label": "A", "description": "no segments here"}],
            }
        ]
    },
}


class DecideStrictFailOpenTest(unittest.TestCase):
    def setUp(self):
        # Reload so MAX_DENIALS / module state is pristine per test.
        importlib.reload(contract_hook)
        self.gaps = contract_hook.find_gaps(GAPPY_INPUT["tool_input"])
        self.assertTrue(self.gaps, "fixture should have contract gaps")

    def test_counter_write_oserror_fails_open_not_infinite_deny(self):
        """If persisting the retry counter raises OSError, the hook must
        allow (fail open) on THIS call, not silently fall through to deny
        while leaving the counter forever un-incremented (== infinite loop)."""

        import builtins
        real_open = builtins.open

        def boom_on_write(path, mode="r", *a, **kw):
            if "w" in mode:
                raise OSError("read-only filesystem (simulated)")
            return real_open(path, mode, *a, **kw)

        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            with unittest.mock.patch("builtins.open", boom_on_write):
                contract_hook.decide_strict(self.gaps, GAPPY_INPUT)

        out = stdout.getvalue().strip()
        self.assertTrue(out, "hook must emit a JSON decision even when the counter can't persist")
        payload = json.loads(out)
        decision = payload["hookSpecificOutput"]["permissionDecision"]
        self.assertEqual(
            decision, "allow",
            "must fail OPEN when the retry counter can't be written, else every "
            "future call also fails to persist -> counter never reaches "
            "MAX_DENIALS -> infinite deny loop",
        )
        # Cause must be named on stderr, one line, naming the underlying issue.
        self.assertTrue(stderr.getvalue().strip(), "must emit a one-line stderr note naming the cause")
        self.assertIn("persist", stderr.getvalue().lower())

    def test_no_gaps_still_silently_allows(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            contract_hook.decide_strict([], GAPPY_INPUT)
        self.assertEqual(stdout.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
