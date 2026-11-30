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

# ---------- Helpers ----------
def money(value):
    """Format one numeric amount as rupee millions for metric cards."""
    if pd.isna(value):
        return "—"
    value = float(value)
    sign = "-" if value < 0 else ""
    return f"{sign}₹{abs(value) / 1_000_000:,.2f}M"


def is_money_column(column_name):
    """Identify monetary columns while excluding counts, durations and ratios."""
    name = str(column_name).lower()

    non_money_terms = (
        "month", "count", "number", "rate", "ratio", "coverage",
        "percent", "percentage", "probability", "scenario",
        "production", "units", "quantity", "events", "records",
        "shortage_months", "disruption_months", "better_count",
        "worse_count", "paired_scenarios"
    )
    if any(term in name for term in non_money_terms):
        return False

    money_terms = (
        "cash", "revenue", "collection", "arrears", "obligation",
        "receivable", "cost", "profit", "expense", "payment",
        "payroll_due", "payroll_paid", "supplier_due", "supplier_paid",
        "operations_due", "operations_paid", "interest_due",
        "interest_paid", "a_minus_b", "difference", "inventory_value",
        "ebitda", "ebit", "debt", "capital", "funding"
    )
    return any(term in name for term in money_terms)


def format_exposure_months(value):
    """
    Arrears exposure-months is a time-accumulated money measure:
    monthly arrears balances summed across time (₹-months), not a
    single point-in-time debt balance.
    """
    if pd.isna(value):
        return "—"
    value = float(value)
    sign = "-" if value < 0 else ""
    return f"{sign}₹{abs(value) / 1_000_000_000:,.2f}B·months"


def format_rate(value):
    """Display a fractional rate such as 0.0444 as 4.44%."""
    if pd.isna(value):
        return "—"
    value = float(value)
    if 0 <= value <= 1:
        value *= 100
    return f"{value:,.2f}%"


def format_financial_df(df):
    """
    Apply display-only formatting:
    - monetary balances/flows -> ₹ millions
    - arrears exposure -> ₹ billions·months
    - rate columns -> percentages
    - month-count columns -> months

    The underlying DataFrame and source CSV values remain unchanged.
    """
    if df is None or df.empty:
        return df

    formatters = {}
    for col in df.columns:
        name = str(col).lower()

        if not pd.api.types.is_numeric_dtype(df[col]):
            continue

        if "arrears_exposure_months" in name:
            formatters[col] = format_exposure_months
        elif name.endswith("_rate") or name.endswith("_percentage"):
            formatters[col] = format_rate
        elif (
            "months_with_arrears" in name
            or name.endswith("_months")
        ):
            formatters[col] = lambda value: (
                "—" if pd.isna(value) else f"{value:,.2f} months"
            )
        elif is_money_column(col):
            formatters[col] = money

    return df.style.format(formatters, na_rep="—") if formatters else df


def display_table(df, **kwargs):
    """Use the shared currency formatter for every displayed dataframe."""
    if df is None:
        st.info("No data available for this table.")
        return
    st.dataframe(format_financial_df(df), use_container_width=True, **kwargs)


def bool_rate(series):
    if series is None or len(series) == 0:
        return 0.0
    s = series
    if s.dtype == object:
        s = s.astype(str).str.lower().map({"true": True, "false": False})
    return float(pd.Series(s).fillna(False).astype(bool).mean() * 100)


def preview_notice():
    st.info(
        "Prototype preview mode: add your exported Kaggle CSV files to the "
        "`data/` folder to replace illustrative interface values with actual results."
    )


def ensure_bool(df, col):
    if col in df.columns and df[col].dtype == object:
        df[col] = df[col].astype(str).str.lower().map({"true": True, "false": False}).fillna(False)
    return df

# ---------- Header ----------
st.markdown('<div class="mirror-kicker">REALITY ENGINEERING / DECISION INTELLIGENCE</div>', unsafe_allow_html=True)
st.markdown('<div class="mirror-title">MIRROR <span style="color:#80aaff">∞</span></div>', unsafe_allow_html=True)
st.markdown('<div class="mirror-subtitle">Stress-test decisions. Expose failure paths. Inspect the evidence before execution.</div>', unsafe_allow_html=True)
st.write("")

if not has_real_data:
    preview_notice()

# ---------- Pages ----------
if page == "Command Center":
    st.markdown("### Command Center")
    st.caption("A unified view of the simulated world, adversarial pressure and model-integrity evidence.")

    if has_real_data:
        scenario_count = summary["scenario_id"].nunique() if "scenario_id" in summary else 0
        policy_count = summary["policy"].nunique() if "policy" in summary else 0
        records = len(monthly)
        mean_min_cash = summary["minimum_cash"].mean() if "minimum_cash" in summary else np.nan
        mean_final_cash = summary["final_cash"].mean() if "final_cash" in summary else np.nan
        shortage_rate = (summary["cash_shortage_months"].gt(0).mean() * 100
                         if "cash_shortage_months" in summary else np.nan)
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Scenarios", f"{scenario_count:,}")
        c2.metric("Scenario-policy runs", f"{len(summary):,}")
        c3.metric("Monthly records", f"{records:,}")
        c4.metric("Runs with cash shortage", f"{shortage_rate:.1f}%" if pd.notna(shortage_rate) else "—")

        left,right = st.columns([1.25,1])
        with left:
            st.markdown("#### Policy outcome overview")
            if "policy" in summary and "final_cash" in summary:
                chart = summary.groupby("policy", as_index=False)["final_cash"].mean()
                chart["final_cash_millions"] = chart["final_cash"] / 1_000_000
                fig = px.bar(chart, x="policy", y="final_cash_millions", title="Mean final cash by payment policy")
                fig.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    yaxis_title="Mean final cash (₹ millions)",
                    yaxis_tickprefix="₹",
                    yaxis_ticksuffix="M"
                )
                st.plotly_chart(fig, use_container_width=True)
        with right:
            st.markdown("#### Evidence snapshot")
            if audit is not None and "status" in audit:
                passed = int((audit["status"] == "PASS").sum())
                failed = int((audit["status"] == "FAIL").sum())
                st.metric("Integrity checks passed", f"{passed}/{len(audit)}")
                st.metric("Checks requiring review", failed)
            else:
                st.metric("Integrity report", "Not loaded")
            st.markdown('<div class="mirror-card"><b>Decision status</b><br><span style="color:#ffcc80">CONDITIONAL — NOT AUTHORIZED</span><p class="small-muted">The simulation exposes modeled risks; it does not certify a real-world decision as safe.</p></div>', unsafe_allow_html=True)
    else:
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Simulation horizon", "36 months")
        c2.metric("Stress dimensions", "4")
        c3.metric("Decision policies", "3")
        c4.metric("Execution status", "Not authorized")
        st.markdown("#### The MIRROR workflow")
        stages = [
            ("01", "CREATE WORLD", "Define agents, resources, constraints and starting conditions."),
            ("02", "SIMULATE", "Establish a baseline trajectory over time."),
            ("03", "ATTACK", "Introduce adverse conditions and compound shocks."),
            ("04", "INTERVENE", "Compare alternative decisions against the same scenario."),
            ("05", "AUDIT", "Check internal consistency, assumptions and failure evidence."),
        ]
        cols = st.columns(5)
        for col,(num,title,desc) in zip(cols,stages):
            with col:
                st.markdown(f'<div class="mirror-card"><div class="mirror-kicker">{num}</div><h4>{title}</h4><p class="small-muted">{desc}</p></div>', unsafe_allow_html=True)
        st.write("")
        st.markdown("#### What MIRROR is designed to answer")
        st.markdown(
            "- What can go wrong if this decision is executed?\n"
            "- Under which conditions does the system fail?\n"
            "- Which intervention changes the outcome, and at what cost?\n"
            "- Which conclusions are supported by model evidence, and which remain assumptions?"
        )

elif page == "World & Scenarios":
    st.markdown("### World & Scenario Explorer")
    st.caption("Inspect precomputed scenario trajectories. Interactive controls select existing runs; they do not silently alter the simulation.")

    if has_real_data:
        scenario_ids = sorted(monthly["scenario_id"].dropna().unique().tolist())
        selected = st.selectbox("Scenario", scenario_ids)
        policies = sorted(monthly["policy"].dropna().unique().tolist())
        selected_policy = st.selectbox("Payment policy", policies)
        view = monthly[(monthly["scenario_id"] == selected) & (monthly["policy"] == selected_policy)].sort_values("month")
        if not view.empty:
            k1,k2,k3 = st.columns(3)
            k1.metric("Final cash", money(view["closing_cash"].iloc[-1]))
            k2.metric("Minimum cash", money(view["closing_cash"].min()))
            k3.metric("Final arrears", money(view["total_arrears"].iloc[-1]))
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=view["month"], y=view["closing_cash"] / 1_000_000, name="Closing cash", mode="lines+markers"))
            fig.add_trace(go.Scatter(x=view["month"], y=view["total_arrears"] / 1_000_000, name="Total arrears", mode="lines"))
            fig.update_layout(
                template="plotly_dark",
                title=f"{selected} · {selected_policy}",
                xaxis_title="Month",
                yaxis_title="₹ millions",
                yaxis_tickprefix="₹",
                yaxis_ticksuffix="M",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig, use_container_width=True)
            with st.expander("Inspect monthly records"):
                display_table(view)
        else:
            st.warning("No records found for this selection.")
    else:
        st.markdown("#### Scenario controls — interface preview")
        st.selectbox("World template", ["Manufacturing business", "Water monitoring network (planned)", "Custom world"])
        st.selectbox("Scenario family", ["Baseline", "Revenue contraction", "Supplier disruption", "Delayed customer collections", "Compound adversarial shock"])
        st.slider("Revenue shock (%)", 0, 50, 10)
        st.slider("Material cost increase (%)", 0, 50, 10)
        st.slider("Customer collection delay (months)", 0, 4, 1)
        st.button("Run scenario", disabled=True, help="Connect the simulation engine before enabling this control.")
        st.caption("Controls are intentionally disabled until connected to the real simulation engine.")

elif page == "Decision Comparison":
    st.markdown("### Decision & Intervention Comparison")
    st.caption("Compare policies using matched scenario IDs so differences are not confused with scenario difficulty.")
    if has_real_data:
        if policy_metrics is not None:
            st.markdown("#### Aggregate policy metrics")
            display_table(policy_metrics)
        elif "policy" in summary:
            metric_cols = [c for c in ["minimum_cash","final_cash","final_total_arrears","cash_shortage_months","operational_disruption_months"] if c in summary]
            display_table(summary.groupby("policy")[metric_cols].mean().reset_index())
        if paired is not None:
            st.markdown("#### Paired scenario differences")
            display_table(paired)
        if "policy" in summary and "final_cash" in summary:
            chart_data = summary.copy()
            chart_data["final_cash_millions"] = chart_data["final_cash"] / 1_000_000
            fig = px.box(chart_data, x="policy", y="final_cash_millions", points="outliers", title="Distribution of final cash by policy")
            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis_title="Final cash (₹ millions)",
                yaxis_tickprefix="₹",
                yaxis_ticksuffix="M"
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Once the exported summary and paired-comparison CSVs are loaded, this page will display real policy outcomes.")
        st.markdown("**Planned comparison dimensions**")
        st.write("Liquidity survival · Final cash · Ending arrears · Operational disruption · Reserve preservation")
        st.button("Compare interventions", disabled=True)

elif page == "Failure Analysis":
    st.markdown("### Failure Analysis")
    st.caption("Trace how liquidity stress, unpaid obligations and operational disruption interact.")
    if has_real_data:
        if "cash_shortage" in monthly and "operational_disruption" in monthly:
            df = monthly.copy()
            df = ensure_bool(df, "cash_shortage")
            df = ensure_bool(df, "operational_disruption")
            cross = pd.crosstab(df["cash_shortage"], df["operational_disruption"])
            st.markdown("#### Cash shortage vs operational disruption")
            display_table(cross)
        if disruption is not None:
            st.markdown("#### Disruption drivers by policy")
            display_table(disruption)
        if "operational_disruption" in monthly and "month" in monthly:
            df = monthly.copy()
            df = ensure_bool(df, "operational_disruption")
            trend = df.groupby(["month","policy"], as_index=False)["operational_disruption"].sum()
            fig = px.line(trend, x="month", y="operational_disruption", color="policy", title="Operational disruption events by month")
            fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_title="Affected scenario-policy records")
            st.plotly_chart(fig, use_container_width=True)
        if "scenario_id" in summary and "cash_shortage_months" in summary:
            st.markdown("#### Most affected scenario-policy runs")
            cols = [c for c in ["scenario_id","policy","cash_shortage_months","operational_disruption_months","final_total_arrears"] if c in summary]
            display_table(summary.sort_values("cash_shortage_months", ascending=False)[cols].head(15))
    else:
        st.info("Failure maps and scenario-level traces will populate when Kaggle exports are added.")
        st.markdown("**Failure pathways to inspect**")
        st.write("Revenue shock → collection shortfall → cash shortage → unpaid obligations → supplier/workforce disruption.")

elif page == "Model Integrity":
    st.markdown("### Model Integrity & Evidence")
    st.caption("Internal arithmetic checks are necessary, but do not prove that assumptions match reality.")
    if audit is not None:
        st.markdown("#### Forensic validation checks")
        if "status" in audit:
            passed = int((audit["status"] == "PASS").sum())
            failed = int((audit["status"] == "FAIL").sum())
            a,b = st.columns(2)
            a.metric("Passed", passed)
            b.metric("Failed / review", failed)
        display_table(audit)
    else:
        st.info("No forensic test export loaded yet.")
    if integrity_report:
        st.markdown("#### Audit report metadata")
        st.json(integrity_report)
    st.markdown("#### Evidence boundaries")
    st.warning(
        "A passing internal consistency test only shows that selected equations reconcile. "
        "It does not validate input data, economic assumptions, causal relationships, or real-world safety."
    )
    st.markdown("**Current execution status: NOT AUTHORIZED**")

# ---------- Footer ----------
st.divider()
st.markdown(
    '<div class="small-muted">MIRROR ∞ · Decision Crash-Test Laboratory · Prototype build · '
    'Simulation outputs are conditional on modeled assumptions. Not a real-world safety certification.</div>',
    unsafe_allow_html=True
)
