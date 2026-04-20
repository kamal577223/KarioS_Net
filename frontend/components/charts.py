import pandas as pd
import plotly.express as px
import streamlit as st


def render_traffic_volume_chart(traffic_df: pd.DataFrame) -> None:
    st.subheader("Traffic Volume Over Time")
    if traffic_df.empty:
        st.info("No traffic data available.")
        return

    chart_df = traffic_df.sort_values("timestamp").copy()
    chart_df["minute"] = chart_df["time"].dt.strftime("%H:%M:%S")
    grouped = chart_df.groupby("minute", as_index=False)["size"].sum().tail(60)

    fig = px.line(grouped, x="minute", y="size", template="plotly_dark", markers=True)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=280)
    st.plotly_chart(fig, use_container_width=True)


def render_threat_severity_chart(alerts_df: pd.DataFrame) -> None:
    st.subheader("Threat Severity Distribution")
    if alerts_df.empty:
        st.info("No alerts yet.")
        return

    counts = alerts_df["severity"].value_counts().rename_axis("severity").reset_index(name="count")
    color_map = {"High": "#ef4444", "Medium": "#f59e0b", "Low": "#22c55e"}
    fig = px.pie(counts, names="severity", values="count", color="severity", color_discrete_map=color_map, template="plotly_dark")
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=280)
    st.plotly_chart(fig, use_container_width=True)


def render_attack_type_chart(alerts_df: pd.DataFrame) -> None:
    st.subheader("Attack Type Frequency")
    if alerts_df.empty:
        st.info("No attack types available.")
        return

    counts = alerts_df["attack_type"].value_counts().head(8).rename_axis("attack_type").reset_index(name="count")
    fig = px.bar(counts, x="attack_type", y="count", template="plotly_dark", color="count", color_continuous_scale="Oranges")
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=280, xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)
