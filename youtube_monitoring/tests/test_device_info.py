"""MQTT 기기 정보 테스트 (1.6.3: 제조사·모델·버전은 평범한 값)."""
from __future__ import annotations

import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app import mqtt_publisher  # noqa: E402


class FakeClient:
    def __init__(self) -> None:
        self.pubs: list[tuple[str, str, bool]] = []

    def publish(self, topic, payload, retain=False, qos=0):
        self.pubs.append((topic, payload, retain))


class DeviceInfoTest(unittest.TestCase):
    def test_discovery_uses_plain_device_details(self):
        pub = mqtt_publisher.MqttPublisher("core-mosquitto")
        pub.client = FakeClient()
        pub._connected = True
        pub.publish_discovery()
        configs = [json.loads(p) for t, p, _r in pub.client.pubs if t.endswith("/config")]
        self.assertEqual(len(configs), 6)  # 추천 3개 + 쿠키 상태 + 추천 개수 + 최근 시청
        # 식별자·이름은 예전과 같음 → HA가 새 기기를 만들지 않고 기존 기기 정보만 바꿈
        expected = {
            "identifiers": ["youtube_monitoring"],
            "name": "YouTube Monitoring",
            "manufacturer": "YouTube Monitoring",
            "model": "Service",
            "sw_version": mqtt_publisher.ADDON_VERSION,
        }
        for cfg in configs:
            self.assertEqual(cfg["device"], expected)

    def test_version_matches_config_yaml(self):
        with open(os.path.join(ROOT, "config.yaml"), encoding="utf-8") as f:
            m = re.search(r'^version:\s*"([^"]+)"', f.read(), re.M)
        self.assertIsNotNone(m)
        self.assertEqual(mqtt_publisher.ADDON_VERSION, m.group(1))

    def test_no_sponsor_details_in_publisher(self):
        with open(os.path.join(ROOT, "app", "mqtt_publisher.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertIsNone(re.search(r"\d{3,4}-\d{3,4}-\d{3,4}", src))  # 계좌번호 모양
        self.assertIsNone(re.search(r"[가-힣]\*[가-힣]", src))  # 가린 이름 모양


if __name__ == "__main__":
    unittest.main()
