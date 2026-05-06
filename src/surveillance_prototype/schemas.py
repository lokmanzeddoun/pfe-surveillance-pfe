from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Zone:
    id: str
    label: str
    type: str
    polygon: list[tuple[float, float]]


@dataclass(frozen=True)
class DetectionEvent:
    event_id: str
    camera_id: str
    timestamp: str
    frame_index: int
    event_type: str
    object: str
    track_id: int | None
    confidence: float
    bbox: tuple[float, float, float, float]
    zone: str | None
    severity: str

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["bbox"] = list(self.bbox)
        return payload


@dataclass(frozen=True)
class AlertEvent:
    event_id: str
    camera_id: str
    timestamp: str
    frame_index: int
    event_type: str
    object: str
    track_id: int | None
    confidence: float
    bbox: tuple[float, float, float, float]
    zone: str
    severity: str
    rule_id: str
    alert_message: str
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["bbox"] = list(self.bbox)
        return payload

