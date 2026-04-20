import importlib.util
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DEPLOY_SCRIPT = ROOT / "deception" / "deploy_ghost.py"


def _load_engine_class():
    if not DEPLOY_SCRIPT.exists():
        return None
    spec = importlib.util.spec_from_file_location("deploy_ghost_module", DEPLOY_SCRIPT)
    if not spec or not spec.loader:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "VortexDeceptionEngine", None)


def _engine():
    engine_cls = _load_engine_class()
    if engine_cls is None:
        return None
    try:
        return engine_cls()
    except Exception:
        return None


def _list_ghost_containers(engine) -> list:
    if not engine or not getattr(engine, "client", None):
        return []
    try:
        return engine.client.containers.list(all=True, filters={"label": "vortex_system=true"})
    except Exception:
        return []


def render_deployment_panel(deception_df: pd.DataFrame, metrics: dict) -> None:
    st.subheader("Ghost Node Deployment Panel")

    col1, col2, col3 = st.columns(3)
    deploy = col1.button("Deploy Ghost Node", type="primary")
    stop = col2.button("Stop Ghost Node")
    restart = col3.button("Restart Ghost Node")

    attacker_ip = st.text_input("Target IP for manual deployment", value="192.168.1.100")
    service_type = st.selectbox("Template / Service Type", ["ssh", "http"], index=0)

    engine = _engine()
    containers = _list_ghost_containers(engine)

    if deploy:
        if engine:
            engine.trigger_ghost_service(attacker_ip=attacker_ip, service_type=service_type)
            st.success(f"Deployment requested for {attacker_ip}.")
        else:
            st.error("Deception engine unavailable.")

    if stop:
        stopped = 0
        for c in containers:
            try:
                if c.status == "running":
                    c.stop(timeout=2)
                    stopped += 1
            except Exception:
                continue
        st.warning(f"Stop command issued for {stopped} ghost nodes.")

    if restart:
        restarted = 0
        for c in containers:
            try:
                c.restart(timeout=2)
                restarted += 1
            except Exception:
                continue
        st.info(f"Restart command issued for {restarted} ghost nodes.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Active Ghost Nodes", len([c for c in containers if c.status == "running"]))
    c2.metric("Deployed Templates", metrics.get("templates", 0))
    c3.metric("Interaction Sessions", metrics.get("interaction_sessions", 0))

    if not deception_df.empty:
        view = deception_df[["time", "target_ip", "decoy_type", "status", "container_id"]].copy()
        view["time"] = view["time"].dt.strftime("%Y-%m-%d %H:%M:%S")
        st.dataframe(view.head(40), use_container_width=True, hide_index=True)
    else:
        st.caption("No deception sessions logged yet.")
