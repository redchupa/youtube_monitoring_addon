"""직접 포트(Ingress 없이) 접속: 비밀번호 없으면 꺼짐, 있으면 Basic 인증 + 보기 전용."""
from __future__ import annotations

import base64
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import main  # noqa: E402
from app import direct_access  # noqa: E402

PASSWORD = "correct-horse"


def basic(password: str) -> dict:
    return {"Authorization": "Basic " + base64.b64encode(f"x:{password}".encode()).decode()}


class DirectAccessTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = HTTPServer(("127.0.0.1", 0), main.YouTubeMonitoringHandler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        patcher = mock.patch.dict(os.environ, {"SUPERVISOR_TOKEN": "x"})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.old_guard = main._direct_guard

    def tearDown(self) -> None:
        main._direct_guard = self.old_guard
        self.server.shutdown()
        self.server.server_close()

    def req(self, path: str, method: str = "GET", headers: dict | None = None) -> int:
        data = b"{}" if method == "POST" else None
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method,
                                   headers=headers or {})
        try:
            with urllib.request.urlopen(r, timeout=10) as res:
                return res.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_off_without_password(self) -> None:
        main._direct_guard = direct_access.DirectAccessGuard("")
        self.assertEqual(self.req("/"), 403)
        self.assertEqual(self.req("/api/history"), 403)
        self.assertEqual(self.req("/api/history", headers=basic(PASSWORD)), 403)

    def test_password_and_read_only(self) -> None:
        main._direct_guard = direct_access.DirectAccessGuard(PASSWORD)
        self.assertEqual(self.req("/api/stats"), 401)
        self.assertEqual(self.req("/api/stats", headers=basic("wrong-pass")), 401)
        self.assertEqual(self.req("/api/stats", headers=basic(PASSWORD)), 200)
        self.assertEqual(self.req("/", headers=basic(PASSWORD)), 200)
        self.assertEqual(self.req("/api/refresh/recommended", "POST", basic(PASSWORD)), 403)
        self.assertEqual(self.req("/api/cookies", "POST", basic(PASSWORD)), 403)

    def test_health_stays_open(self) -> None:
        main._direct_guard = direct_access.DirectAccessGuard("")
        self.assertEqual(self.req("/api/health"), 200)


if __name__ == "__main__":
    unittest.main()
