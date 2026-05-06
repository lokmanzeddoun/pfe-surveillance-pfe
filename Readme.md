# Intelligent Surveillance System

## Project Scope

The initial PFE scope is defined in [PFE-Scope-Document-v1.md](PFE-Scope-Document-v1.md).

## First Prototype

The first implementation is a warehouse **Camera Agent Prototype**:

```text
local video
-> YOLO detection/tracking
-> zone mapping
-> restricted-zone intrusion rule
-> JSONL events and alerts
-> Streamlit dashboard
```

### Setup

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### Run From CLI

```bash
PYTHONPATH=src .venv/bin/python -m surveillance_prototype.run \
  --video data/videos/sample.mp4 \
  --config configs/warehouse_v1.yaml
```

Generated logs:

- `outputs/events.jsonl`
- `outputs/alerts.jsonl`

### Run Dashboard

```bash
PYTHONPATH=src .venv/bin/streamlit run app/streamlit_app.py
```

### Run Tests

The core rule and pipeline tests do not require YOLO, OpenCV, or Streamlit:

```bash
PYTHONPATH=src python -m unittest discover -s tests
```

## Keywords
* Distributed Across Agents
* Intelligent System
* Surveillance
* Specialized Agent
* Collaboration with agents
* Interpretation of scene
