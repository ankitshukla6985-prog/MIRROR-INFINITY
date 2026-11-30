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
