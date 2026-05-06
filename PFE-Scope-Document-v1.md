# PFE Scope Document - Version 1

## Title

**A privacy-aware multi-agent intelligent surveillance system for detecting abnormal events and generating explainable alerts in a monitored warehouse.**

## 1. Problem

Traditional surveillance systems depend heavily on human operators. In a monitored site such as a warehouse, operators may miss important events when several cameras are active at the same time, especially during night shifts, busy periods, or when the event is subtle. Classical camera systems also tend to work as isolated streams: they record video, but they do not easily coordinate information from multiple cameras, produce structured event data, or explain why an alert was generated.

The objective of this project is to design and prototype a privacy-aware multi-agent intelligent surveillance system capable of detecting abnormal situations, coordinating information between specialized agents, and generating explainable alerts for a human operator. The system is intended to support human decision-making, not replace the operator or perform biometric identification.

## 2. Proposed Solution

The proposed system uses specialized AI agents that cooperate through structured events. Each camera has a perception agent that analyzes video, detects people and objects, tracks them across frames, and produces local observations. An anomaly agent checks whether these observations match suspicious or abnormal situations. A fusion agent combines evidence from one or more cameras. An alert agent decides whether the event should be shown to the operator. An explanation agent generates a short human-readable justification based only on the evidence produced by the system.

The project will start with a simple event-driven architecture:

```mermaid
flowchart LR
    V[Video input] --> CA[Camera Agent]
    CA --> E[Structured Events]
    E --> AN[Anomaly Agent]
    AN --> FU[Fusion Agent]
    FU --> AL[Alert Agent]
    AL --> EX[Explanation Agent]
    EX --> DB[(Event Log)]
    EX --> UI[Operator Dashboard]
```

The first prototype will focus on a single camera or a video file. Multi-camera fusion, advanced simulation, ROS 2, Kafka, drones, and reinforcement learning are considered later extensions after the core video-to-event pipeline works reliably.

## 3. Frozen Scope for Version 1

### Monitored Environment

The first monitored environment is a **warehouse** with fixed cameras observing:

- an entrance area,
- a storage area,
- a restricted zone,
- and a loading or corridor area.

This environment is concrete, semi-closed, and defendable for a PFE. It allows meaningful abnormal-event detection without requiring public-space surveillance, facial recognition, or biometric identification.

### Events to Detect

Version 1 will focus on three abnormal events:

| Event | Description | Example Alert |
|---|---|---|
| Restricted-zone intrusion | A person enters a marked restricted zone, especially after authorized hours. | "Unauthorized presence detected in restricted zone." |
| Abandoned object | An object remains stationary in a monitored area after the person who left it moves away. | "Possible abandoned object detected near storage area." |
| Person lying or falling | A person appears to fall or remain lying on the ground. | "Possible fall or person-down event detected." |

Crowd detection, abnormal movement, audio anomalies, PTZ control, drones, and simulation are useful extensions, but they are intentionally excluded from the first implementation scope.

## 4. Agent Roles

| Agent | Role in Version 1 |
|---|---|
| Camera Agent | Reads video, detects people and objects, tracks them, maps detections to zones, and emits structured events. |
| Anomaly Agent | Applies simple rules to detect intrusion, abandoned object, and person-down candidates. |
| Fusion Agent | Combines event evidence. In Version 1, this can be minimal because the first demo uses one camera. |
| Alert Agent | Assigns severity, filters low-value events, and creates alerts for the operator. |
| Explanation Agent | Generates a short explanation using event type, object, zone, timestamp, confidence, and rule trigger. |

## 5. First Implementation Target

Version 1 will process a video input, detect people and objects using YOLO, track them across frames, detect simple abnormal events using rules, and generate alerts in a dashboard or event log.

The first technical milestone is:

**Build a simple video analysis pipeline that detects people/objects and produces structured events.**

Example event:

```json
{
  "camera_id": "cam_01",
  "timestamp": "2026-05-06T14:30:00",
  "event_type": "person_detected",
  "object": "person",
  "confidence": 0.91,
  "zone": "entrance",
  "severity": "low"
}
```

Example abnormal alert:

```json
{
  "camera_id": "cam_01",
  "timestamp": "2026-05-06T19:15:32",
  "event_type": "restricted_zone_intrusion",
  "object": "person",
  "track_id": 17,
  "confidence": 0.88,
  "zone": "restricted_storage",
  "severity": "high",
  "explanation": "A person entered the restricted storage zone after authorized hours."
}
```

## 6. Technologies

| Part | Tool for First Prototype |
|---|---|
| Detection | YOLO / Ultralytics |
| Tracking | ByteTrack or BoT-SORT |
| Backend | Python FastAPI |
| Agent logic | Custom Python agents first; LangGraph later if needed |
| Dashboard | Streamlit first, React later if needed |
| Database/logs | JSONL file first, then SQLite |
| Video source | Public dataset video, sample warehouse-like video, or webcam/video file |

The first prototype should avoid ROS 2, Kafka, MARL, drones, full simulation, facial recognition, and large-scale multi-camera deployment. Those are advanced extensions, not starting requirements.

## 7. First Demo

The first demo will be a **Camera Agent Prototype**:

```text
Video input
-> detect person/object
-> track object
-> check if object enters restricted zone
-> create structured event
-> generate alert
-> display or save the alert
```

Example rule:

```text
IF person enters restricted zone after 18:00
THEN generate alert: "Unauthorized presence detected"
```

This demo gives a visible result quickly and creates the foundation needed for later agents. Once the system can produce reliable structured events, the anomaly, fusion, alert, and explanation agents can be improved incrementally.

## 8. Evaluation Criteria

Success will be evaluated using:

| Criterion | Metric |
|---|---|
| Detection quality | Precision, recall, and confidence of detected people/objects |
| Tracking quality | Track consistency and number of ID switches |
| Event quality | Correct abnormal events vs missed events |
| False alerts | False alerts per video or per hour |
| Alert latency | Time between event occurrence and generated alert |
| Explanation quality | Whether the alert explanation references the correct object, zone, time, and rule |
| Privacy alignment | No facial recognition, no biometric identity, minimal saved evidence |

For the first prototype, evaluation can be scenario-based: run a few videos with known events and manually compare generated events against expected events.

## 9. First Two Weeks Plan

### Week 1 - Understanding and Scope

Tasks:

1. Finalize the monitored environment: warehouse.
2. Finalize the three first abnormal events: restricted-zone intrusion, abandoned object, and person lying/falling.
3. Draw the first architecture.
4. Read 5-8 papers or technical sources about intelligent surveillance, video anomaly detection, multi-agent systems, agentic AI, and explainable alerts.
5. Prepare a 2-4 page scope document explaining the problem, objectives, architecture, and first prototype.

Output:

**A clear PFE scope document and first architecture.**

### Week 2 - First Prototype

Tasks:

1. Install YOLO / Ultralytics.
2. Test object detection on a video.
3. Add tracking with ByteTrack or BoT-SORT.
4. Convert detections and tracks into JSON events.
5. Save events to JSONL or SQLite.
6. Add a simple restricted-zone rule.

Output:

**A working script that reads a video and generates surveillance events.**

## 10. Immediate Answers

### 1. What place am I monitoring?

I will monitor a warehouse using fixed video cameras.

### 2. What are the 3 events I want to detect?

The first three events are restricted-zone intrusion, abandoned object, and person lying or falling.

### 3. What agents will exist in my system?

The system will include a Camera Agent, Anomaly Agent, Fusion Agent, Alert Agent, and Explanation Agent.

### 4. What will be my first demo?

The first demo will analyze a video, detect people and objects, track them, check whether a person enters a restricted zone after authorized hours, and generate a structured alert.

### 5. How will I evaluate success?

Success will be evaluated using detection accuracy, tracking consistency, false alerts, missed events, alert latency, and the quality of the generated explanation.

## 11. Version 1 Boundary

Version 1 is limited to:

- one warehouse-like monitored environment,
- three abnormal events,
- one video input or one camera stream,
- YOLO-based object detection,
- simple tracking,
- rule-based abnormal-event detection,
- structured JSON events,
- basic alert generation,
- and simple logs or dashboard output.

Anything beyond this boundary belongs to later versions.
