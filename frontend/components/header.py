import streamlit as st


def render_header(status: dict[str, str]) -> None:
    st.markdown(
        f"""
<div style='display:flex;justify-content:space-between;align-items:center;background:#1f2937;border:1px solid #243044;padding:12px 14px;border-radius:12px;'>
  <div>
    <div style='font-size:13px;color:#94a3b8;'>Kairos / GhostNet AI Console</div>
    <div style='font-size:20px;font-weight:700;'>Real-Time Cybersecurity Command Center</div>
  </div>
  <div style='font-weight:700;color:{status['color']};'>{status['icon']} {status['label']}</div>
</div>
""",
        unsafe_allow_html=True,
    )
