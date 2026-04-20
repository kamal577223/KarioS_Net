import streamlit as st


def _metric_card(title: str, value: str, color: str) -> str:
    return f"""
<div style='background:#1f2937;border:1px solid #263549;padding:12px;border-radius:12px;'>
  <div style='color:#94a3b8;font-size:12px;'>{title}</div>
  <div style='font-size:22px;font-weight:700;color:{color};margin-top:4px;'>{value}</div>
</div>
"""


def render_metrics(metrics: dict) -> None:
    c1, c2, c3, c4, c5, c6, c7 = st.columns(7)
    c1.markdown(_metric_card("Total Alerts", str(metrics.get("total_alerts", 0)), "#ef4444"), unsafe_allow_html=True)
    c2.markdown(_metric_card("Active Threats", str(metrics.get("active_threats", 0)), "#f59e0b"), unsafe_allow_html=True)
    c3.markdown(_metric_card("Packets Captured", str(metrics.get("packets_captured", 0)), "#22c55e"), unsafe_allow_html=True)
    c4.markdown(_metric_card("Honeypots Active", str(metrics.get("ghost_nodes_active", 0)), "#22c55e"), unsafe_allow_html=True)
    c5.markdown(_metric_card("Threat Score", str(metrics.get("threat_score", 0)), "#f43f5e"), unsafe_allow_html=True)
    c6.markdown(_metric_card("Blocked IPs", str(metrics.get("blocked_ips", 0)), "#f59e0b"), unsafe_allow_html=True)
    c7.markdown(_metric_card("System Uptime", str(metrics.get("system_uptime", "00:00:00")), "#60a5fa"), unsafe_allow_html=True)
