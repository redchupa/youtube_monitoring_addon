"""Guards for YouTube server-protection logic. Do not delete or weaken (AGENTS.md)."""
from __future__ import annotations

import ast
import os
import sys
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import requests  # noqa: E402

from app import pacing  # noqa: E402


class ServerProtectionTest(unittest.TestCase):
    def test_floor_constant(self):
        self.assertGreaterEqual(pacing.MIN_INTERVAL, 1.0)

    def test_interval_cannot_go_below_floor(self):
        for value in (0, -1, 0.2, float("nan"), None, "fast"):
            with self.subTest(value=value):
                s = pacing.PacedSession(min_interval=value)
                self.assertGreaterEqual(s.min_interval, 1.0)
                s.min_interval = value
                self.assertGreaterEqual(s.min_interval, 1.0)
                s.close()

    def test_requests_are_spaced(self):
        s = pacing.PacedSession()
        self.addCleanup(s.close)
        with mock.patch.object(requests.Session, "request", return_value="ok"):
            s.get("https://example.invalid/a")
            start = time.monotonic()
            s.get("https://example.invalid/b")
        self.assertGreaterEqual(time.monotonic() - start, 0.95)

    def test_cookie_session_is_paced(self):
        src = open(os.path.join(ROOT, "app", "cookie_manager.py"), encoding="utf-8").read()
        self.assertIn("session = PacedSession()", src)
        for node in ast.walk(ast.parse(src)):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "Session" and getattr(node.func.value, "id", "") == "requests"):
                self.fail("cookie_manager.py must not create a plain requests.Session")

    def test_loop_floors(self):
        src = open(os.path.join(ROOT, "main.py"), encoding="utf-8").read()
        consts = {}
        for node in ast.parse(src).body:
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        consts[t.id] = node.value.value
        self.assertGreaterEqual(consts["MIN_SCAN_INTERVAL"], 30)
        self.assertGreaterEqual(consts["MIN_RECOMMENDED_INTERVAL"], 60)
        self.assertGreaterEqual(consts["SUBSCRIPTIONS_INTERVAL"], 120)
        self.assertGreaterEqual(consts["REQUEST_GAP_SEC"], 2)
        self.assertGreaterEqual(consts["REFRESH_COOLDOWN_SEC"], 600)
        self.assertIn('paced_interval(opts.get("scan_interval", 60), MIN_SCAN_INTERVAL)', src)

    def test_provenance(self):
        self.assertTrue(pacing.PROVENANCE.startswith("rk-"))


if __name__ == "__main__":
    unittest.main()
