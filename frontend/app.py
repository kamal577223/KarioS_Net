import time

import streamlit as st
from streamlit_autorefresh import st_autorefresh

from components.alerts_table import render_alert_feed, render_search_export, render_threat_panel
from components.charts import render_attack_type_chart, render_threat_severity_chart, render_traffic_volume_chart
from components.deployment_panel import render_deployment_panel
from components.header import render_header
from components.logs_view import render_terminal_logs
from components.map import render_attack_map
from components.metrics import render_metrics
from components.sidebar import render_sidebar
from utils.data_loader import build_live_snapshot
from utils.realtime_updater import trigger_realtime_refresh
from utils.status_manager import determine_system_status

st.set_page_config(page_title="Kairos | Vortex Cyber Defense", page_icon="???", layout="wide", initial_sidebar_state="expanded")


def apply_theme(is_light: bool) -> None:
    if is_light:
        bg = "#f8fafc"
        sidebar = "#e2e8f0"
        card = "#ffffff"
        text = "#0f172a"
    else:
        bg = "#0b1220"
        sidebar = "#111827"
        card = "#1f2937"
        text = "#e5e7eb"

    st.markdown(
        f"""
    <style>
      :root {{
        --bg: {bg};
        --sidebar: {sidebar};
        --card: {card};
        --accent: #22c55e;
        --warn: #f59e0b;
        --danger: #ef4444;
      }}
      .stApp {{ background: var(--bg); color: {text}; }}
      section[data-testid="stSidebar"] {{ background: var(--sidebar); }}
      div[data-testid="stMetricValue"] {{ color: var(--accent); }}
      .stDataFrame, .stTable {{ background: var(--card); }}
    </style>
    """,
        unsafe_allow_html=True,
    )


trigger_realtime_refresh(interval_ms=2000)
st_autorefresh(interval=2000, key="dashboard_refresh")
trigger_realtime_refresh(interval_ms=2000)
with st.spinner("Syncing live telemetry..."):
    snapshot = build_live_snapshot()

status = determine_system_status(snapshot)
restart_clicked = render_sidebar(status, snapshot["connections"])

if restart_clicked:
    st.session_state["boot_ts"] = time.time()
    st.toast("System restart command issued.")
    st.rerun()

apply_theme(st.session_state.get("light_mode", False))
render_header(status)
st.write("")
render_metrics(snapshot["metrics"])
st.write("")


traffic_df = snapshot["traffic"]
alerts_df = snapshot["alerts"]
deception_df = snapshot["deception"]
ml = snapshot["ml"]
insights = snapshot["insights"]



def page_overview():
    c1, c2 = st.columns(2)
    with c1:
        render_traffic_volume_chart(traffic_df)
    with c2:
        render_threat_severity_chart(alerts_df)

    c3, c4 = st.columns([1.2, 1])
    with c3:
        render_threat_panel(alerts_df)
        render_attack_map(snapshot['insights'].get('geo_points', []))
    with c4:
        st.subheader("ML Anomaly Detection Status")
        st.success(f"Model Status: {ml.get('model_status', 'Unavailable')}")
        st.metric("Anomaly Score", f"{ml.get('anomaly_score', 0.0):.2f}")
        st.metric("Last Prediction", ml.get("last_prediction", "N/A"))
        st.metric("Detection Count", ml.get("detection_count", 0))

        st.subheader("Security Insights")
        st.write(f"Top Attacking IPs: {insights.get('top_attacking_ips', [])}")
        st.write(f"Most Frequent Attack: {insights.get('most_frequent_attack', 'N/A')}")
        st.write(f"Average Detection Time: {insights.get('average_detection_time', 0.0):.2f}s")
        st.write(f"Risk Score: {insights.get('risk_score', 0)} / 100")
        st.write(f"Cowrie Attack Count: {snapshot['metrics'].get('cowrie_total_attacks', 0)}")
        st.write(f"Cowrie Top Attacker: {snapshot['metrics'].get('cowrie_top_attacker', 'N/A')}")
        st.write(f"Commands Captured: {snapshot['metrics'].get('commands_captured', 0)}")



def page_traffic_capture():
    st.subheader("Live Network Traffic Monitor")
    if traffic_df.empty:
        st.warning("Traffic source unavailable. System Status: WARNING")
        return

    view = traffic_df[["src", "dst", "proto_label", "size", "timestamp"]].copy().head(120)
    view.columns = ["Source IP", "Destination IP", "Protocol", "Packet Count", "Timestamp"]
    view["Timestamp"] = view["Timestamp"].apply(lambda x: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(float(x))))
    st.dataframe(view, use_container_width=True, hide_index=True)
    render_traffic_volume_chart(traffic_df)



def page_ml_detection():
    st.subheader("Step 3: ML Anomaly Detection")
    st.write(f"Model Status: **{ml.get('model_status', 'Unavailable')}**")
    st.write(f"Anomaly Score: **{ml.get('anomaly_score', 0.0):.2f}**")
    st.write(f"Last Prediction: **{ml.get('last_prediction', 'N/A')}**")
    st.write(f"Detection Count: **{ml.get('detection_count', 0)}**")

    render_attack_type_chart(alerts_df)



def page_deception():
    render_deployment_panel(deception_df, snapshot["metrics"])



def page_forensics():
    st.subheader("Step 6: Forensic Intelligence")
    render_search_export(alerts_df)
    render_terminal_logs()



def page_insights():
    st.subheader("Step 7: Security Insights")
    c1, c2 = st.columns(2)
    with c1:
        render_attack_type_chart(alerts_df)
    with c2:
        render_alert_feed(alerts_df)

    st.markdown("### Summary")
    st.write(f"Top Attacking IPs: {insights.get('top_attacking_ips', [])}")
    st.write(f"Most Frequent Attack: {insights.get('most_frequent_attack', 'N/A')}")
    st.write(f"Average Detection Time: {insights.get('average_detection_time', 0.0):.2f}s")
    st.write(f"Risk Score: {insights.get('risk_score', 0)} / 100")


if hasattr(st, "navigation") and hasattr(st, "Page"):
    pages = {
        "Dashboard Overview": [st.Page(page_overview, title="Dashboard Overview", icon=":material/dashboard:")],
        "Step 1 & 2: Traffic Capture": [st.Page(page_traffic_capture, title="Step 1 & 2: Traffic Capture", icon=":material/network_check:")],
        "Step 3: ML Anomaly Detection": [st.Page(page_ml_detection, title="Step 3: ML Anomaly Detection", icon=":material/psychology:")],
        "Step 4 & 5: Deception Deployment": [st.Page(page_deception, title="Step 4 & 5: Deception Deployment", icon=":material/security:")],
        "Step 6: Forensic Intelligence": [st.Page(page_forensics, title="Step 6: Forensic Intelligence", icon=":material/manage_search:")],
        "Step 7: Security Insights": [st.Page(page_insights, title="Step 7: Security Insights", icon=":material/insights:")],
    }
    navigation = st.navigation(pages, position="sidebar")
    navigation.run()
else:
    legacy_pages = {
        "Dashboard Overview": page_overview,
        "Step 1 & 2: Traffic Capture": page_traffic_capture,
        "Step 3: ML Anomaly Detection": page_ml_detection,
        "Step 4 & 5: Deception Deployment": page_deception,
        "Step 6: Forensic Intelligence": page_forensics,
        "Step 7: Security Insights": page_insights,
    }
    choice = st.sidebar.radio("Navigation", list(legacy_pages.keys()))
    legacy_pages[choice]()
