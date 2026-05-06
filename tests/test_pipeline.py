from __future__ import annotations

import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from surveillance_prototype.config import OutputConfig, load_config
from surveillance_prototype.pipeline import SurveillancePipeline
from surveillance_prototype.schemas import DetectionEvent


class FakeDetectionSource:
    def iter_events(self, video_path, config):
        yield DetectionEvent(
            event_id="evt-1",
            camera_id=config.camera.camera_id,
            timestamp="2026-05-06T19:15:00",
            frame_index=10,
            event_type="person_detected",
            object="person",
            track_id=1,
            confidence=0.9,
            bbox=(800, 200, 900, 400),
            zone="restricted_storage",
            severity="low",
        )


class PipelineTests(unittest.TestCase):
    def test_pipeline_writes_events_and_alerts(self) -> None:
        base_config = load_config("configs/warehouse_v1.yaml")
        with tempfile.TemporaryDirectory() as tmpdir:
            config = replace(
                base_config,
                outputs=OutputConfig(
                    events_path=Path(tmpdir) / "events.jsonl",
                    alerts_path=Path(tmpdir) / "alerts.jsonl",
                ),
            )
            result = SurveillancePipeline(config, FakeDetectionSource()).run("unused.mp4")

            self.assertEqual(len(result.events), 1)
            self.assertEqual(len(result.alerts), 1)
            self.assertTrue(result.events_path.exists())
            self.assertTrue(result.alerts_path.exists())


if __name__ == "__main__":
    unittest.main()

