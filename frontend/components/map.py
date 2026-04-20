import folium
import streamlit as st
from streamlit_folium import folium_static


def render_attack_map(geo_points: list[dict]) -> None:
    st.subheader("Live Attack Map")

    if not geo_points:
        st.info("No geolocation points available yet.")
        return

    center = [20.0, 0.0]
    try:
        first = geo_points[0]
        if first.get("lat") is not None and first.get("lon") is not None:
            center = [first["lat"], first["lon"]]
    except Exception:
        pass

    m = folium.Map(location=center, zoom_start=2, tiles="CartoDB dark_matter")
    for point in geo_points:
        lat = point.get("lat")
        lon = point.get("lon")
        if not lat or not lon:
            continue
        popup = f"{point.get('city', 'Unknown')}, {point.get('country', 'Unknown')}<br>{point.get('ip', 'Unknown')}<br>{point.get('isp', 'Unknown')}"
        folium.CircleMarker(location=[lat, lon], radius=6, color="#f97316", fill=True, fill_opacity=0.8, popup=popup).add_to(m)

    folium_static(m, width=800, height=450)
