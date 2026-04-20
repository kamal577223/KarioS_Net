import streamlit as st


def trigger_realtime_refresh(interval_ms: int = 2000) -> None:
    try:
        from streamlit_autorefresh import st_autorefresh

        st_autorefresh(interval=interval_ms, key="kairos_autorefresh")
    except Exception:
        st.caption("Auto-refresh helper unavailable. Install `streamlit-autorefresh`.")
