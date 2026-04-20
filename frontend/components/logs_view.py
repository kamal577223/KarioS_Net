import streamlit as st
from utils.data_loader import load_command_logs

def render_terminal_logs():
    st.subheader("Forensic Logging & Command Capture")
    st.markdown("---")
    
    logs = load_command_logs(limit=50)
    if logs.empty:
        st.warning("No captured commands available yet.")
        return

    for _, row in logs.head(30).iterrows():
        ts = row.get('time')
        if hasattr(ts, 'strftime'):
            ts = ts.strftime('%Y-%m-%d %H:%M:%S')
        st.markdown(f"**[{ts}]** `Source: {row.get('src_ip', 'unknown')}`")
        st.code(str(row.get('command', '')), language="bash")