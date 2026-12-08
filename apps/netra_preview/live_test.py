"""Streamlit controls for the shared synthetic scoring demo."""
from pathlib import Path
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apps.netra_sandbox.sandbox import SAMPLES, Sandbox

PROTOCOLS = {6: "TCP", 17: "UDP"}
FIELDS = (
    ("Duration (microseconds)", 1, 60_000_000),
    ("Forward packets", 1, 100_000),
    ("Backward packets", 0, 100_000),
    ("Bytes per packet", 1, 65_535),
)


@st.cache_resource
def load_model():
    return Sandbox(ROOT, model_dir=Path(__file__).with_name("model"))


def live_test(_flows, _palette):
    st.info("These inputs are synthetic. The model score is an example for review.")
    choice = st.selectbox("Sample flow", tuple(SAMPLES))
    defaults = SAMPLES[choice]
    with st.form(f"live_test_{choice}"):
        protocol = st.selectbox("Protocol", tuple(PROTOCOLS),
                                index=tuple(PROTOCOLS).index(defaults[0]),
                                format_func=PROTOCOLS.__getitem__)
        values = [
            st.number_input(label, min_value=minimum, max_value=maximum, value=default, step=1)
            for (label, minimum, maximum), default in zip(FIELDS, defaults[1:], strict=True)
        ]
        submitted = st.form_submit_button("Analyze")
    if not submitted:
        return
    try:
        sandbox = load_model()
        score, flagged = sandbox.analyze((protocol, *values))
    except (ImportError, OSError, RuntimeError, ValueError):
        st.error("The model could not run. Check the model files and installed dependencies.")
        return

    st.write("**Synthetic input:** " + ", ".join(
        [PROTOCOLS[protocol], *(f"{label}: {value:,}" for (label, _, _), value in zip(FIELDS, values, strict=True))]
    ))
    st.write(f"**Score:** {score:.8f}  |  **Threshold:** {sandbox.threshold:.8f}")
    st.write("**Result:** Flagged for review" if flagged else "**Result:** Not flagged for review")
    st.write(
        "The score is above the threshold, so this flow is flagged for review."
        if flagged else "The score did not exceed the threshold, so this flow was not flagged for review."
    )
