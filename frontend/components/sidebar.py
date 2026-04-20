import streamlit as st


def render_sidebar(status: dict[str, str], connections: dict[str, bool]) -> bool:
    st.sidebar.markdown("## Kairos")
    st.sidebar.caption("Vortex Cyber Defense")
    st.sidebar.markdown(
        f"""
<div style='background:#111827;border:1px solid {status['color']};padding:10px;border-radius:10px;margin-bottom:8px;'>
  <div style='font-size:12px;color:#9ca3af;'>System Status</div>
  <div style='font-weight:700;color:{status['color']};'>{status['icon']} {status['label']}</div>
</div>
""",
        unsafe_allow_html=True,
    )

    is_light = st.sidebar.toggle("Light Mode", value=st.session_state.get("light_mode", False))
    st.session_state["light_mode"] = is_light

    st.sidebar.markdown("---")
    st.sidebar.caption("Live Connections")
    for name, ok in connections.items():
        icon = "??" if ok else "??"
        st.sidebar.write(f"{icon} {name.replace('_', ' ').title()}")

    st.sidebar.markdown("---")
    restart_clicked = st.sidebar.button("System Restart")
    return restart_clicked
