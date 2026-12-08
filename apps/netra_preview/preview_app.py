"""Standalone NETRA Interface Preview."""
import json
from pathlib import Path

import streamlit as st

from preview_theme import PALETTES, apply_theme
from preview_views import alerts, analytics, command_center, flow_explorer

st.set_page_config(page_title="NETRA | Interface Preview", layout="wide")

pages = {
    "Command Center": command_center,
    "Network Traffic Analytics": analytics,
    "Threat Alerts": alerts,
    "Flow Explorer": flow_explorer,
}
with st.sidebar:
    st.markdown("### NETRA")
    st.caption("Interface Preview")
    page = st.radio("Navigation", tuple(pages), key="preview_page")
    theme = st.radio("Appearance", ("Dark", "Light"), horizontal=True, key="preview_theme")
    st.divider()
    st.caption("Illustrative fixtures only · IP-1")

palette = PALETTES[theme]
apply_theme(palette)
st.html("""
    <div class="netra-shell">
      <p class="netra-eyebrow">INTERFACE PREVIEW</p>
      <h1>NETRA</h1>
      <p>Network Threat Intelligence</p>
    </div>
    <p class="netra-banner" role="note">ILLUSTRATIVE UI DATA — NOT MODEL OUTPUT</p>
""")
st.header(page)

# This fixed path is the only data source used by the application.
fixture_path = Path(__file__).with_name("fixtures.json")
with fixture_path.open(encoding="utf-8") as file:
    fixtures = json.load(file)
if fixtures.get("source") != "illustrative" or fixtures.get("model_output") is not False:
    st.error("The bundled fixture is missing its illustrative provenance.")
    st.stop()

pages[page](fixtures["flows"], palette)
