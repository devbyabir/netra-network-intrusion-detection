"""Palette shared by the dashboard, tables and Plotly charts."""
import streamlit as st

PALETTES = {
    "Dark": {
        "base": "#0b1220", "panel": "#142135", "text": "#eff5ff",
        "muted": "#b0c1d8", "border": "#3c526f", "accent": "#68e1ce",
    },
    "Light": {
        "base": "#f1f5fa", "panel": "#ffffff", "text": "#15243b",
        "muted": "#4b6079", "border": "#b8c6d7", "accent": "#006c61",
    },
}


def apply_theme(palette):
    # Only internal palette constants enter this stylesheet.
    st.html(f"""
        <style>
        .stApp {{
            --netra-base: {palette["base"]};
            --netra-panel: {palette["panel"]};
            --netra-text: {palette["text"]};
            --netra-muted: {palette["muted"]};
            --netra-border: {palette["border"]};
            --netra-accent: {palette["accent"]};
            background: var(--netra-base);
            color: var(--netra-text);
        }}
        .stApp [data-testid="stHeader"] {{ background: var(--netra-base); }}
        .stApp [data-testid="stSidebar"],
        .stApp [data-testid="stMetric"],
        .stApp [data-baseweb="input"] {{
            background: var(--netra-panel);
            color: var(--netra-text);
        }}
        .stApp :is(h1, h2, h3, p, label, input, legend) {{ color: var(--netra-text); }}
        .stApp [data-testid="stCaptionContainer"] p {{ color: var(--netra-muted); }}
        .stApp :focus-visible {{ outline: 2px solid var(--netra-accent); outline-offset: 2px; }}
        .netra-shell, .netra-banner {{
            padding: 1rem 1.25rem;
            border: 1px solid var(--netra-border);
            border-radius: .75rem;
            background: var(--netra-panel);
        }}
        .netra-shell h1 {{ margin: 0; padding: 0; letter-spacing: .12em; }}
        .netra-shell p {{ margin: .25rem 0; }}
        .netra-shell .netra-eyebrow, .stApp .netra-banner {{
            color: var(--netra-accent);
            font-weight: 700;
            letter-spacing: .06em;
        }}
        .netra-banner {{ margin: .75rem 0 0; border-left: .3rem solid var(--netra-accent); }}
        .netra-table {{
            overflow-x: auto;
            background: var(--netra-panel);
            border: 1px solid var(--netra-border);
            border-radius: .65rem;
        }}
        .netra-table table {{ border-collapse: collapse; width: 100%; }}
        .netra-table caption {{ text-align: left; padding: .8rem; font-weight: 700; }}
        .netra-table :is(th, td) {{
            text-align: left;
            padding: .65rem .8rem;
            border-top: 1px solid var(--netra-border);
        }}
        </style>
    """)
    if palette == PALETTES["Light"]:
        # Streamlit 1.67 renders these controls and portal menus with its own palette.
        st.html("""
            <style>
            .stApp [data-testid="stTextInputRootElement"],
            .stApp :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"])
                div:has(> input[role="combobox"]) {
                background-color: var(--netra-panel);
                border-color: #70839b;
                color: var(--netra-text);
            }
            .stApp :is([data-testid="stTextInput"], [data-testid="stSelectbox"],
                [data-testid="stMultiSelect"]) input {
                background-color: transparent;
                color: var(--netra-text);
            }
            .stApp :is([data-testid="stTextInput"], [data-testid="stSelectbox"],
                [data-testid="stMultiSelect"]) input::placeholder {
                color: var(--netra-muted);
                opacity: 1;
            }
            .stApp :is([data-testid="stTextInput"], [data-testid="stSelectbox"],
                [data-testid="stMultiSelect"]) button {
                color: var(--netra-muted);
            }
            .stApp [data-testid="stMultiSelect"] div:has(> button[aria-label="Open"]) {
                background-color: var(--netra-panel);
                border-color: #70839b;
            }
            .stApp [data-testid="stMultiSelect"] button[aria-label="Open"] {
                background-color: var(--netra-base);
                color: var(--netra-text);
                border-inline-start: 1px solid #70839b;
            }
            .stApp [data-testid="stMultiSelect"] button[aria-label="Open"] svg {
                fill: currentColor;
            }
            .stApp [data-testid="stMultiSelect"] button[aria-label="Open"]:hover {
                background-color: #e2eeec;
                color: var(--netra-accent);
            }
            .stApp [data-testid="stMultiSelect"] div:has(> button[aria-label="Open"]):focus-within {
                border-color: var(--netra-accent);
            }
            .stApp [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
                opacity: 1;
            }
            .stApp [data-testid="stTextInputRootElement"]:focus-within,
            .stApp :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"])
                div:has(> input[role="combobox"]):focus-within {
                border-color: var(--netra-accent);
            }
            :is([data-testid="stSelectboxVirtualDropdown"], [data-testid="stMultiSelectDropdown"]) {
                background-color: #ffffff;
                border: 1px solid #70839b;
                color: #15243b;
            }
            :is([data-testid="stSelectboxVirtualDropdown"], [data-testid="stMultiSelectDropdown"])
                [role="option"] {
                color: #15243b;
            }
            :is([data-testid="stSelectboxVirtualDropdown"], [data-testid="stMultiSelectDropdown"])
                :is([data-hovered], [data-focused]) [data-item-hl] {
                background-color: #e2eeec;
            }
            .stApp [data-testid="stRadioOption"] > div > div:first-child {
                background-color: var(--netra-panel);
                border: 1px solid #70839b;
            }
            .stApp [data-testid="stRadioOption"][data-selected] > div > div:first-child {
                background-color: var(--netra-accent);
                border-color: var(--netra-accent);
            }
            .stApp [data-testid="stRadioOption"][data-selected] > div > div:first-child > div {
                background-color: var(--netra-panel);
            }
            .stApp [data-testid="stRadioOption"][data-focus-visible] {
                outline: 2px solid var(--netra-accent);
            }
            </style>
        """)
