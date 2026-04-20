import pandas as pd
import streamlit as st


def render_threat_panel(alerts_df: pd.DataFrame) -> None:
    st.subheader("Live Threat Detection Panel")
    if alerts_df.empty:
        st.info("No alerts detected.")
        return

    view = alerts_df[["time", "attack_type", "severity", "confidence", "status", "attacker_ip"]].copy()
    view["time"] = view["time"].dt.strftime("%Y-%m-%d %H:%M:%S")

    def severity_color(sev: str) -> str:
        sev = str(sev).lower()
        if sev == "high":
            return "background-color:#7f1d1d;color:#fecaca"
        if sev == "medium":
            return "background-color:#78350f;color:#fde68a"
        return "background-color:#14532d;color:#bbf7d0"

    styled = view.head(30).style.applymap(severity_color, subset=["severity"])
    st.dataframe(styled, use_container_width=True, hide_index=True)


def render_alert_feed(alerts_df: pd.DataFrame) -> None:
    st.subheader("Alerts Feed")
    if alerts_df.empty:
        st.info("No latest alerts.")
        return

    latest = alerts_df.head(20)
    for _, row in latest.iterrows():
        sev = str(row.get("severity", "Low"))
        color = "#22c55e" if sev == "Low" else "#f59e0b" if sev == "Medium" else "#ef4444"
        st.markdown(
            f"<div style='border-left:4px solid {color};background:#1f2937;padding:8px 10px;border-radius:6px;margin-bottom:6px;'>"
            f"<b>{row.get('time').strftime('%H:%M:%S')}</b> | {row.get('attacker_ip')} | {row.get('attack_type')}"
            f"<span style='float:right;color:{color};font-weight:700'>{sev}</span></div>",
            unsafe_allow_html=True,
        )


def render_search_export(alerts_df: pd.DataFrame) -> None:
    st.subheader("Search / Filter Logs")
    if alerts_df.empty:
        st.info("No alert logs to filter.")
        return

    term = st.text_input("Search by IP, attack type, or status", value="")
    severity = st.selectbox("Severity Filter", ["All", "High", "Medium", "Low"], index=0)

    df = alerts_df.copy()
    if term.strip():
        mask = (
            df["attacker_ip"].astype(str).str.contains(term, case=False, na=False)
            | df["attack_type"].astype(str).str.contains(term, case=False, na=False)
            | df["status"].astype(str).str.contains(term, case=False, na=False)
        )
        df = df[mask]

    if severity != "All":
        df = df[df["severity"].astype(str).str.lower() == severity.lower()]

    view = df[["time", "attacker_ip", "attack_type", "severity", "confidence", "status"]].copy()
    view["time"] = view["time"].dt.strftime("%Y-%m-%d %H:%M:%S")
    st.dataframe(view.head(200), use_container_width=True, hide_index=True)

    csv = view.to_csv(index=False).encode("utf-8")
    st.download_button("Export Logs to CSV", csv, file_name="kairos_alert_logs.csv", mime="text/csv")
