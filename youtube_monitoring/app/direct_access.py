"""Password gate for the optional direct web port (access without Home Assistant Ingress).

Ingress requests are already authenticated by Home Assistant. A request that reaches the
app's published host port skips the HA login entirely, so it must carry its own credential:

- No ``web_password`` set → direct access is off (403 page explaining how to turn it on).
- ``web_password`` set → HTTP Basic auth; the user name is ignored, only the password counts.
- Repeated wrong passwords from one address lock that address out for a while (429).

The comparison is constant time and nothing here logs the submitted password.
"""
from __future__ import annotations

import base64
import binascii
import hmac
import threading
import time

OK = "ok"
DISABLED = "disabled"
DENIED = "denied"
LOCKED = "locked"

MAX_FAILURES = 10
FAILURE_WINDOW_SECONDS = 10 * 60
LOCKOUT_SECONDS = 15 * 60
MAX_TRACKED_ADDRESSES = 4096
MIN_PASSWORD_LENGTH = 8

REALM = 'Basic realm="Direct access (password)", charset="UTF-8"'

DISABLED_PAGE = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>직접 접속 꺼짐</title></head>
<body style="font-family:sans-serif;max-width:40em;margin:3em auto;padding:0 1em;line-height:1.6">
<h1>직접 접속이 꺼져 있습니다</h1>
<p>이 포트로 바로 들어오면 Home Assistant 로그인을 거치지 않습니다. 그래서 비밀번호를 정하기 전에는 열리지 않습니다.</p>
<p>Home Assistant 사이드바에서 열거나, 앱의 <b>구성</b> 탭에서 <code>web_password</code>(외부 접속 비밀번호, 8자 이상)를 정한 뒤 앱을 다시 시작하세요.</p>
<hr><p>Direct access is off. Open the app from the Home Assistant sidebar, or set <code>web_password</code>
(at least 8 characters) in the app configuration and restart the app.</p>
</body></html>"""


def normalize_password(value) -> str:
    """Option value → password, or "" (off) when missing or too short."""
    if not isinstance(value, str):
        return ""
    value = value.strip()
    return value if len(value) >= MIN_PASSWORD_LENGTH else ""


def _password_from_header(header) -> str | None:
    if not header or not isinstance(header, str) or not header.startswith("Basic "):
        return None
    try:
        raw = base64.b64decode(header[6:].strip(), validate=True).decode("utf-8")
    except (binascii.Error, ValueError, UnicodeDecodeError):
        return None
    _user, sep, password = raw.partition(":")
    return password if sep else None


class DirectAccessGuard:
    def __init__(self, password, *, clock=time.monotonic):
        self.password = normalize_password(password)
        self._clock = clock
        self._lock = threading.Lock()
        self._failures: dict[str, list[float]] = {}
        self._locked_until: dict[str, float] = {}

    @property
    def enabled(self) -> bool:
        return bool(self.password)

    def check(self, address, header) -> str:
        if not self.password:
            return DISABLED
        address = address or "?"
        now = self._clock()
        with self._lock:
            until = self._locked_until.get(address, 0.0)
            if until > now:
                return LOCKED
            if until:
                del self._locked_until[address]
        provided = _password_from_header(header)
        if provided is not None and hmac.compare_digest(
            provided.encode("utf-8"), self.password.encode("utf-8")
        ):
            with self._lock:
                self._failures.pop(address, None)
            return OK
        if provided is None:
            # No credentials yet: the browser shows its password prompt. Not a failure.
            return DENIED
        with self._lock:
            if len(self._failures) >= MAX_TRACKED_ADDRESSES and address not in self._failures:
                self._failures.clear()
            recent = [t for t in self._failures.get(address, []) if now - t < FAILURE_WINDOW_SECONDS]
            recent.append(now)
            if len(recent) >= MAX_FAILURES:
                self._failures.pop(address, None)
                if len(self._locked_until) >= MAX_TRACKED_ADDRESSES:
                    self._locked_until.clear()
                self._locked_until[address] = now + LOCKOUT_SECONDS
                return LOCKED
            self._failures[address] = recent
        return DENIED
