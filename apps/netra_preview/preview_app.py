"""Standalone NETRA Interface Preview."""
import json
from pathlib import Path

import streamlit as st

from live_test import live_test
from preview_theme import PALETTES, apply_theme
from preview_views import alerts, analytics, command_center, flow_explorer

st.set_page_config(page_title="NETRA | Interface Preview", layout="wide")

def overview(flows, _palette):
    st.markdown(
        "Network traffic can hide attacks. NETRA studied whether machine learning could "
        "help identify traffic worth a closer look. The project trained and compared "
        "models offline using the improved CIC-IDS-2017 dataset."
    )
    st.info(
        f"The dashboard charts use {len(flows)} illustrative records. "
        "Live Test runs the trained model on synthetic inputs."
    )

    st.subheader("How model scoring works")
    step_one, step_two, step_three = st.columns(3)
    with step_one:
        st.markdown("**1. Network flow**")
        st.write("Start with a summary of data sent between two points on a network.")
    with step_two:
        st.markdown("**2. The model gives a score**")
        st.write("The trained model uses details about the flow to calculate a score.")
    with step_three:
        st.markdown("**3. Flag for review**")
        st.write("A score above the threshold flags the flow for review. A flag does not confirm an attack.")

    st.subheader("What you can explore")
    for name, description in page_descriptions.items():
        st.markdown(f"- **{name}**: {description}")

    st.subheader("Glossary")
    st.markdown(
        "- **Flow:** A summary of data sent between two points on a network.\n"
        "- **Protocol:** A set of rules for exchanging data. TCP checks delivery, "
        "UDP sends data without checking delivery, and ICMP carries network status messages.\n"
        "- **Alert:** A notice that a flow may need a closer look.\n"
        "- **Severity:** A label showing how urgently an alert should be reviewed.\n"
        "- **Threshold:** The score a flow must exceed to be flagged for review."
    )


pages = {
    "Overview": overview,
    "Live Test": live_test,
    "Command Center": command_center,
    "Network Traffic Analytics": analytics,
    "Threat Alerts": alerts,
    "Flow Explorer": flow_explorer,
}
page_descriptions = {
    "Live Test": "Edit a synthetic flow and see how the trained model scores it.",
    "Command Center": "See a quick summary of the sample traffic and alerts to get your bearings.",
    "Network Traffic Analytics": "Use charts to compare the types of traffic in the sample records.",
    "Threat Alerts": "See example alerts and how their severity labels can guide what to review first.",
    "Flow Explorer": "Search and filter individual records to see the details behind the summary.",
}
with st.sidebar:
    st.markdown("### NETRA")
    st.caption("Interface Preview")
    page = st.radio("Navigation", tuple(pages), key="preview_page")
    theme = st.radio("Appearance", ("Dark", "Light"), horizontal=True, key="preview_theme")
    st.divider()
    st.caption("Synthetic inputs only" if page == "Live Test" else "Illustrative data only")

palette = PALETTES[theme]
apply_theme(palette)
banner = ("SYNTHETIC INPUTS ONLY" if page == "Live Test"
          else "ILLUSTRATIVE UI DATA - NOT MODEL OUTPUT")
st.html(f"""
    <div class="netra-shell">
      <p class="netra-eyebrow">INTERFACE PREVIEW</p>
      <h1>NETRA</h1>
      <p>Network Threat Intelligence</p>
    </div>
    <p class="netra-banner" role="note">{banner}</p>
""")
st.header(page)
if page in page_descriptions:
    st.write(page_descriptions[page])

# This fixed path is the only data source used by the application.
fixture_path = Path(__file__).with_name("fixtures.json")
with fixture_path.open(encoding="utf-8") as file:
    fixtures = json.load(file)
if fixtures.get("source") != "illustrative" or fixtures.get("model_output") is not False:
    st.error("The bundled fixture is missing its illustrative provenance.")
    st.stop()

pages[page](fixtures["flows"], palette)
