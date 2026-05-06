from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, time

from surveillance_prototype.config import AppConfig
from surveillance_prototype.schemas import AlertEvent, DetectionEvent


@dataclass
class CameraAgent:
    config: AppConfig

    def normalize_event(self, event: DetectionEvent) -> DetectionEvent:
        return event


@dataclass
class AnomalyAgent:
    config: AppConfig
    last_alert_by_track: dict[tuple[str, int | None, str], datetime] = field(default_factory=dict)

    def evaluate(self, event: DetectionEvent) -> str | None:
        if event.object != "person":
            return None
        if event.zone not in self.config.restricted_zone_ids:
            return None
        if not _is_after_policy_time(event.timestamp, self.config.policy.restricted_after):
            return None
        if self._inside_cooldown(event):
            return None
        self._remember_alert(event)
        return "restricted_zone_after_hours"

    def _inside_cooldown(self, event: DetectionEvent) -> bool:
        key = ("restricted_zone_after_hours", event.track_id, event.zone or "unknown")
        previous = self.last_alert_by_track.get(key)
        if previous is None:
            return False
        elapsed = (_parse_timestamp(event.timestamp) - previous).total_seconds()
        return elapsed < self.config.policy.alert_cooldown_seconds

    def _remember_alert(self, event: DetectionEvent) -> None:
        key = ("restricted_zone_after_hours", event.track_id, event.zone or "unknown")
        self.last_alert_by_track[key] = _parse_timestamp(event.timestamp)


@dataclass
class AlertAgent:
    config: AppConfig

    def build_alert(self, event: DetectionEvent, rule_id: str, explanation: str) -> AlertEvent:
        return AlertEvent(
            event_id=f"alert-{event.event_id}",
            camera_id=event.camera_id,
            timestamp=event.timestamp,
            frame_index=event.frame_index,
            event_type="restricted_zone_intrusion",
            object=event.object,
            track_id=event.track_id,
            confidence=event.confidence,
            bbox=event.bbox,
            zone=event.zone or "unknown",
            severity="high",
            rule_id=rule_id,
            alert_message="Unauthorized presence detected",
            explanation=explanation,
        )


@dataclass
class ExplanationAgent:
    config: AppConfig

    def explain(self, event: DetectionEvent, rule_id: str) -> str:
        zone_label = _zone_label(event.zone, self.config)
        policy_time = self.config.policy.restricted_after
        if rule_id == "restricted_zone_after_hours":
            return (
                f"A person track entered {zone_label} after the authorized time "
                f"of {policy_time}."
            )
        return f"A surveillance rule was triggered in {zone_label}."


def _zone_label(zone_id: str | None, config: AppConfig) -> str:
    if zone_id is None:
        return "an unknown zone"
    for zone in config.zones:
        if zone.id == zone_id:
            return zone.label
    return zone_id


def _is_after_policy_time(timestamp: str, policy_time: str) -> bool:
    event_time = _parse_timestamp(timestamp).time()
    hour, minute = policy_time.split(":", maxsplit=1)
    threshold = time(hour=int(hour), minute=int(minute))
    return event_time >= threshold


def _parse_timestamp(timestamp: str) -> datetime:
    return datetime.fromisoformat(timestamp)

