from __future__ import annotations

import argparse
from pathlib import Path

from surveillance_prototype.config import load_config
from surveillance_prototype.pipeline import SurveillancePipeline
from surveillance_prototype.yolo_engine import UltralyticsDetectionSource


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the warehouse surveillance prototype.")
    parser.add_argument("--video", required=True, help="Path to a local video file.")
    parser.add_argument("--config", default="configs/warehouse_v1.yaml", help="Path to YAML config.")
    args = parser.parse_args()

    video_path = Path(args.video)
    if not video_path.exists():
        raise SystemExit(f"Video file does not exist: {video_path}")

    config = load_config(args.config)
    pipeline = SurveillancePipeline(config=config, detector=UltralyticsDetectionSource())
    result = pipeline.run(video_path)

    print(f"Events written: {len(result.events)} -> {result.events_path}")
    print(f"Alerts written: {len(result.alerts)} -> {result.alerts_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

