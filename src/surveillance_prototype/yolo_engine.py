from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

from surveillance_prototype.config import AppConfig
from surveillance_prototype.schemas import DetectionEvent
from surveillance_prototype.zones import resolve_zone


@dataclass
class UltralyticsDetectionSource:
    """Adapter around Ultralytics YOLO tracking."""

    def iter_events(self, video_path: str | Path, config: AppConfig):
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError(
                "Ultralytics is not installed. Install dependencies with "
                "`pip install -r requirements.txt`."
            ) from exc

        model = YOLO(config.model.name)
        class_filter = set(config.model.classes)
        start_time = datetime.fromisoformat(config.camera.default_start_time)
        fps = _read_fps(video_path)

        results = model.track(
            source=str(video_path),
            stream=True,
            persist=True,
            tracker=config.model.tracker,
            conf=config.model.confidence_threshold,
            verbose=False,
        )

        for frame_index, result in enumerate(results):
            timestamp = (start_time + timedelta(seconds=frame_index / fps)).replace(microsecond=0)
            names = result.names
            boxes = getattr(result, "boxes", None)
            if boxes is None:
                continue

            for box in boxes:
                class_id = int(box.cls[0])
                object_name = str(names.get(class_id, class_id))
                if object_name not in class_filter:
                    continue
                confidence = float(box.conf[0])
                bbox = tuple(float(value) for value in box.xyxy[0].tolist())
                track_id = _track_id(box)
                zone_id = resolve_zone(bbox, config.zones)
                yield DetectionEvent(
                    event_id=f"evt-{uuid4().hex}",
                    camera_id=config.camera.camera_id,
                    timestamp=timestamp.isoformat(),
                    frame_index=frame_index,
                    event_type=f"{object_name}_detected",
                    object=object_name,
                    track_id=track_id,
                    confidence=round(confidence, 4),
                    bbox=bbox,
                    zone=zone_id,
                    severity="low",
                )


def _track_id(box) -> int | None:
    track_tensor = getattr(box, "id", None)
    if track_tensor is None:
        return None
    return int(track_tensor[0])


def _read_fps(video_path: str | Path) -> float:
    try:
        import cv2
    except ImportError:
        return 30.0

    capture = cv2.VideoCapture(str(video_path))
    fps = capture.get(cv2.CAP_PROP_FPS) or 30.0
    capture.release()
    return float(fps) if fps > 0 else 30.0

