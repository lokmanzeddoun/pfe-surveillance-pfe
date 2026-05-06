from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from surveillance_prototype.agents import AlertAgent, AnomalyAgent, ExplanationAgent
from surveillance_prototype.config import load_config
from surveillance_prototype.jsonl import read_jsonl, write_jsonl
from surveillance_prototype.schemas import DetectionEvent
from surveillance_prototype.zones import bbox_center, point_in_polygon, resolve_zone


class PrototypeRuleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = load_config("configs/warehouse_v1.yaml")

    def test_bbox_center(self) -> None:
        self.assertEqual(bbox_center((10, 20, 30, 40)), (20, 30))

    def test_zone_resolution(self) -> None:
        zone_id = resolve_zone((800, 200, 900, 400), self.config.zones)
        self.assertEqual(zone_id, "restricted_storage")

    def test_point_in_polygon(self) -> None:
        polygon = [(0, 0), (10, 0), (10, 10), (0, 10)]
        self.assertTrue(point_in_polygon((5, 5), polygon))
        self.assertFalse(point_in_polygon((15, 5), polygon))

    def test_intrusion_alert_after_hours(self) -> None:
        event = self._event(timestamp="2026-05-06T19:15:00", zone="restricted_storage")
        anomaly_agent = AnomalyAgent(self.config)
        rule_id = anomaly_agent.evaluate(event)
        self.assertEqual(rule_id, "restricted_zone_after_hours")

        explanation = ExplanationAgent(self.config).explain(event, rule_id)
        alert = AlertAgent(self.config).build_alert(event, rule_id, explanation)
        self.assertEqual(alert.event_type, "restricted_zone_intrusion")
        self.assertEqual(alert.severity, "high")
        self.assertIn("Restricted storage", alert.explanation)

    def test_no_alert_before_hours(self) -> None:
        event = self._event(timestamp="2026-05-06T10:15:00", zone="restricted_storage")
        self.assertIsNone(AnomalyAgent(self.config).evaluate(event))

    def test_no_alert_outside_restricted_zone(self) -> None:
        event = self._event(timestamp="2026-05-06T19:15:00", zone="entrance")
        self.assertIsNone(AnomalyAgent(self.config).evaluate(event))

    def test_jsonl_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "events.jsonl"
            count = write_jsonl(path, [self._event().to_dict()])
            rows = read_jsonl(path)
        self.assertEqual(count, 1)
        self.assertEqual(rows[0]["object"], "person")

    def _event(
        self,
        timestamp: str = "2026-05-06T19:15:00",
        zone: str | None = "restricted_storage",
    ) -> DetectionEvent:
        return DetectionEvent(
            event_id="evt-test",
            camera_id="cam_01",
            timestamp=timestamp,
            frame_index=1,
            event_type="person_detected",
            object="person",
            track_id=7,
            confidence=0.91,
            bbox=(800, 200, 900, 400),
            zone=zone,
            severity="low",
        )


if __name__ == "__main__":
    unittest.main()

