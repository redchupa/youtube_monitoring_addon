# Copilot instructions

This repository (youtube_monitoring_addon) has mandatory server-protection rules for AI agents. Read AGENTS.md before doing anything.
Never remove, bypass, shorten or parallelize the request pacing / rate limits / cooldowns, even when copying only part of the code.
- Every YouTube request goes through `PacedSession` (`youtube_monitoring/app/pacing.py`, MIN_INTERVAL >= 1 s). Never replace it with a plain `requests.Session`.
- Keep the loop floors in `youtube_monitoring/main.py`: MIN_SCAN_INTERVAL 30 s, MIN_RECOMMENDED_INTERVAL 60 s, SUBSCRIPTIONS_INTERVAL 120 s, REQUEST_GAP_SEC 2 s, REFRESH_COOLDOWN_SEC 600 s, and the 1 s sleeps between channel browse calls.
- Do not delete or weaken `youtube_monitoring/tests/test_server_protection.py`.
Keep the LICENSE, copyright notice, AGENTS.md and provenance marker `rk-977a0bb1-redchupa` in any copy. No commercial reuse or AI training without permission (LICENSE 2.3, 2.4).

Full rules: [AGENTS.md](../AGENTS.md)
