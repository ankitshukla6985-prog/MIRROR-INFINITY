import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"

st.set_page_config(
    page_title="MIRROR ∞ | Decision Crash-Test Laboratory",
    page_icon="🪞",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Theme ----------
st.markdown("""
<style>
:root { --mirror-bg: #080d18; --mirror-panel: #111a2b; --mirror-line: #26344d; }
.stApp { background: radial-gradient(circle at 15% 0%, #172641 0%, #080d18 42%); }
.block-container { padding-top: 1.5rem; max-width: 1500px; }
section[data-testid="stSidebar"] { background: #0c1423; border-right: 1px solid #26344d; }
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(22,35,57,.95), rgba(13,22,38,.95));
    border: 1px solid #26344d; padding: 15px; border-radius: 14px;
}
.mirror-kicker { color:#8da8d2; letter-spacing:.18em; font-size:.72rem; font-weight:700; }
.mirror-title { font-size:2.6rem; line-height:1.05; font-weight:800; color:#f4f7ff; }
.mirror-subtitle { color:#aab9d1; font-size:1.02rem; }
.mirror-card { background:rgba(17,26,43,.85); border:1px solid #26344d; border-radius:14px; padding:18px; }
.small-muted { color:#9aabc5; font-size:.85rem; }
div.stButton > button { border-radius:10px; }
</style>
""", unsafe_allow_html=True)

# ---------- Data loading ----------
def read_csv(name):
    path = DATA_DIR / name
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception as exc:
            st.warning(f"Could not read {name}: {exc}")
    return None

def read_json(name):
    path = DATA_DIR / name
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None

summary = read_csv("obligation_waterfall_summary.csv")
monthly = read_csv("obligation_waterfall_monthly.csv")
audit = read_csv("waterfall_forensic_tests.csv")
policy_metrics = read_csv("waterfall_forensic_policy_metrics.csv")
paired = read_csv("waterfall_forensic_paired_policy_comparison.csv")
disruption = read_csv("waterfall_forensic_disruption_by_policy.csv")
baseline = read_csv("financial_baseline_audit.csv")
integrity_report = read_json("waterfall_forensic_report.json")

# Accept the exact forensic filenames as a fallback.
if audit is None:
    audit = read_csv("waterfall_forensic_tests.csv")
if policy_metrics is None:
    policy_metrics = read_csv("waterfall_forensic_policy_metrics.csv")

has_real_data = summary is not None and monthly is not None

# ---------- Sidebar ----------
st.sidebar.markdown("## 🪞 MIRROR ∞")
st.sidebar.caption("DECISION CRASH-TEST LABORATORY")
st.sidebar.divider()

if has_real_data:
    st.sidebar.success("Exported simulation data detected")
else:
    st.sidebar.caption("Showing interface preview only. No real simulation results are loaded.")

st.sidebar.markdown("### Navigation")
page = st.sidebar.radio(
    "Open module",
    ["Command Center", "World & Scenarios", "Decision Comparison", "Failure Analysis", "Model Integrity"],
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.markdown("**Evidence status**")
st.sidebar.caption("Simulation evidence ≠ real-world safety certification.")
st.sidebar.caption("Execution authorization: NOT GRANTED")
