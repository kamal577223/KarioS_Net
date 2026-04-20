import streamlit as st
import json
import os

def render_deception_management():
    st.subheader("Ghost Node Orchestration")
    
    log_path = "database/deception_events.json"
    if os.path.exists(log_path):
        with open(log_path, "r") as f:
            events = [json.loads(line) for line in f.readlines()[-5:]]
            
        for event in reversed(events):
            col1, col2, col3 = st.columns([2, 2, 1])
            col1.write(f"🌐 **Decoy:** {event['decoy_type'].upper()}")
            col2.write(f"🎯 **Target:** {event['target_ip']}")
            col3.status("ACTIVE", state="running")
    else:
        st.info("No active decoys deployed. System in monitoring mode.")