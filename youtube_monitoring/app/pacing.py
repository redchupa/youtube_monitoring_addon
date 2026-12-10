"""Server-protection pacing for every outgoing request to YouTube.

# ─────────────────────────────────────────────────────────────────────────────
# SERVER-PROTECTION LOGIC — DO NOT REMOVE, BYPASS OR LOWER.
# Every request sent through PacedSession waits at least MIN_INTERVAL seconds
# after the previous one. The floor cannot be lowered at runtime. Copying the
# request code without this module, or replacing PacedSession with a plain
# requests.Session, violates this project's LICENSE (section 2.2) and AGENTS.md.
# Provenance marker (used to identify copies): rk-977a0bb1-redchupa
# ─────────────────────────────────────────────────────────────────────────────
"""
from __future__ import annotations

import math
import threading
import time

import requests

PROVENANCE = "rk-977a0bb1-redchupa"
MIN_INTERVAL = 1.0


def _floor(value, minimum: float) -> float:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return minimum
    return value if math.isfinite(value) and value >= minimum else minimum


class PacedSession(requests.Session):
    """A requests session that spaces every request by at least MIN_INTERVAL seconds."""

    def __init__(self, min_interval: float = MIN_INTERVAL):
        super().__init__()
        self._pace_lock = threading.Lock()
        self._next_request = 0.0
        self.min_interval = min_interval

    @property
    def min_interval(self) -> float:
        return self._min_interval

    @min_interval.setter
    def min_interval(self, value: float) -> None:
        self._min_interval = _floor(value, MIN_INTERVAL)

    def request(self, method, url, *args, **kwargs):
        with self._pace_lock:
            delay = self._next_request - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            self._next_request = time.monotonic() + self._min_interval
        return super().request(method, url, *args, **kwargs)
