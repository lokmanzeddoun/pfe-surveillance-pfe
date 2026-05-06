from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Protocol

from surveillance_prototype.agents import AlertAgent, AnomalyAgent, CameraAgent, ExplanationAgent
from surveillance_prototype.config import AppConfig
from surveillance_prototype.jsonl import write_jsonl
from surveillance_prototype.schemas import AlertEvent, DetectionEvent


class DetectionSource(Protocol):
    def iter_events(self, video_path: str | Path, config: AppConfig) -> Iterable[DetectionEvent]:
        ...


@dataclass
class PipelineResult:
    events: list[DetectionEvent]
    alerts: list[AlertEvent]
    events_path: Path
    alerts_path: Path


@dataclass
class SurveillancePipeline:
    config: AppConfig
    detector: DetectionSource

    def run(self, video_path: str | Path) -> PipelineResult:
        camera_agent = CameraAgent(self.config)
        anomaly_agent = AnomalyAgent(self.config)
        alert_agent = AlertAgent(self.config)
        explanation_agent = ExplanationAgent(self.config)

        events: list[DetectionEvent] = []
        alerts: list[AlertEvent] = []

        for raw_event in self.detector.iter_events(video_path, self.config):
            event = camera_agent.normalize_event(raw_event)
            events.append(event)
            rule_id = anomaly_agent.evaluate(event)
            if rule_id is None:
                continue
            explanation = explanation_agent.explain(event, rule_id)
            alerts.append(alert_agent.build_alert(event, rule_id, explanation))

        write_jsonl(self.config.outputs.events_path, (event.to_dict() for event in events))
        write_jsonl(self.config.outputs.alerts_path, (alert.to_dict() for alert in alerts))

        return PipelineResult(
            events=events,
            alerts=alerts,
            events_path=self.config.outputs.events_path,
            alerts_path=self.config.outputs.alerts_path,
        )

