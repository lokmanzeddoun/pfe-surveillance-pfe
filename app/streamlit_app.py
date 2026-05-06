from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import streamlit as st

from surveillance_prototype.config import load_config
from surveillance_prototype.jsonl import read_jsonl
from surveillance_prototype.pipeline import SurveillancePipeline
from surveillance_prototype.yolo_engine import UltralyticsDetectionSource


st.set_page_config(page_title="Warehouse Surveillance Prototype", layout="wide")
st.title("Warehouse Surveillance Prototype")

config_path = st.text_input("Config path", value="configs/warehouse_v1.yaml")
video_path = st.text_input("Local video path", value="data/videos/sample.mp4")

if st.button("Run analysis", type="primary"):
    try:
        config = load_config(config_path)
        pipeline = SurveillancePipeline(config=config, detector=UltralyticsDetectionSource())
        result = pipeline.run(video_path)
        st.success(f"Analysis complete: {len(result.events)} events, {len(result.alerts)} alerts.")
    except Exception as exc:
        st.error(str(exc))

try:
    config = load_config(config_path)
    events = read_jsonl(config.outputs.events_path)
    alerts = read_jsonl(config.outputs.alerts_path)
except Exception:
    events = []
    alerts = []

metric_a, metric_b = st.columns(2)
metric_a.metric("Events", len(events))
metric_b.metric("Alerts", len(alerts))

st.subheader("Alerts")
st.dataframe(alerts, use_container_width=True)

st.subheader("Recent Events")
st.dataframe(events[-100:], use_container_width=True)

