from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from surveillance_prototype.schemas import Zone


@dataclass(frozen=True)
class CameraConfig:
    camera_id: str
    name: str
    default_start_time: str


@dataclass(frozen=True)
class ModelConfig:
    name: str
    confidence_threshold: float
    tracker: str
    classes: list[str]


@dataclass(frozen=True)
class PolicyConfig:
    restricted_after: str
    alert_cooldown_seconds: int


@dataclass(frozen=True)
class OutputConfig:
    events_path: Path
    alerts_path: Path


@dataclass(frozen=True)
class AppConfig:
    camera: CameraConfig
    model: ModelConfig
    policy: PolicyConfig
    zones: list[Zone]
    outputs: OutputConfig

    @property
    def restricted_zone_ids(self) -> set[str]:
        return {zone.id for zone in self.zones if zone.type == "restricted"}


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path)
    data = _load_yaml(config_path)
    base_dir = config_path.parent.parent if config_path.parent.name == "configs" else config_path.parent

    camera = data["camera"]
    model = data["model"]
    policy = data["policy"]
    outputs = data["outputs"]

    return AppConfig(
        camera=CameraConfig(
            camera_id=str(camera["camera_id"]),
            name=str(camera.get("name", camera["camera_id"])),
            default_start_time=str(camera["default_start_time"]),
        ),
        model=ModelConfig(
            name=str(model["name"]),
            confidence_threshold=float(model.get("confidence_threshold", 0.35)),
            tracker=str(model.get("tracker", "bytetrack.yaml")),
            classes=[str(item) for item in model.get("classes", ["person"])],
        ),
        policy=PolicyConfig(
            restricted_after=str(policy.get("restricted_after", "18:00")),
            alert_cooldown_seconds=int(policy.get("alert_cooldown_seconds", 30)),
        ),
        zones=[_parse_zone(zone) for zone in data.get("zones", [])],
        outputs=OutputConfig(
            events_path=_resolve_path(base_dir, outputs.get("events_path", "outputs/events.jsonl")),
            alerts_path=_resolve_path(base_dir, outputs.get("alerts_path", "outputs/alerts.jsonl")),
        ),
    )


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a YAML mapping: {path}")
    return data


def _parse_zone(raw_zone: dict[str, Any]) -> Zone:
    polygon = [tuple(point) for point in raw_zone["polygon"]]
    return Zone(
        id=str(raw_zone["id"]),
        label=str(raw_zone.get("label", raw_zone["id"])),
        type=str(raw_zone.get("type", "normal")),
        polygon=[(float(x), float(y)) for x, y in polygon],
    )


def _resolve_path(base_dir: Path, raw_path: str | Path) -> Path:
    path = Path(raw_path)
    return path if path.is_absolute() else base_dir / path

