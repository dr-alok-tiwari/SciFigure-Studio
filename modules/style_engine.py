"""
SciFigure Studio v2 — Global Style Engine
"""
import streamlit as st
from config import COPYRIGHT, APP_NAME, APP_AUTHOR, APP_AFFIL


def inject_global_css():
    st.markdown("""
<style>
/* ══════════════════════════════════════════════
   BASE
══════════════════════════════════════════════ */
[data-testid="stAppViewContainer"] { background: #F4F8FB; }
[data-testid="stMain"] { padding-top: 1rem; }

/* ══════════════════════════════════════════════
   SIDEBAR BACKGROUND
══════════════════════════════════════════════ */
[data-testid="stSidebar"] > div:first-child {
    background: linear-gradient(175deg, #0F1D2C 0%, #1B3050 55%, #1A2F5A 100%);
}

/* All sidebar text — bright and readable */
[data-testid="stSidebar"] * { color: #CBD8E8 !important; }

/* ══════════════════════════════════════════════
   SIDEBAR BUTTONS — left-aligned, high contrast
══════════════════════════════════════════════ */
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: none !important;
    border-radius: 7px !important;
    width: 100% !important;
    padding: 8px 14px !important;
    /* Left-align the flex container inside the button */
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    text-align: left !important;
    box-shadow: none !important;
    transition: background 0.15s !important;
    font-size: 0.87rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.01em !important;
    color: #C0D4E8 !important;
}

/* Streamlit injects a <p> inside the button — must also be left */
[data-testid="stSidebar"] .stButton > button p,
[data-testid="stSidebar"] .stButton > button span,
[data-testid="stSidebar"] .stButton > button div {
    text-align: left !important;
    color: #C0D4E8 !important;
    width: 100% !important;
    margin: 0 !important;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(44,187,180,0.14) !important;
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] .stButton > button:hover p,
[data-testid="stSidebar"] .stButton > button:hover span {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] .stButton > button:active,
[data-testid="stSidebar"] .stButton > button:focus {
    background: rgba(44,187,180,0.22) !important;
    color: #FFFFFF !important;
    outline: none !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] hr {
    border: none !important;
    border-top: 1px solid #263A52 !important;
    margin: 6px 0 !important;
}

/* ══════════════════════════════════════════════
   CARDS
══════════════════════════════════════════════ */
.sci-card {
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    border: 1px solid #D1E4F0;
    box-shadow: 0 2px 8px rgba(30,111,159,0.06);
    margin-bottom: 16px;
    transition: box-shadow 0.2s, transform 0.15s;
}
.sci-card:hover {
    box-shadow: 0 6px 20px rgba(30,111,159,0.12);
    transform: translateY(-2px);
}
.feature-card {
    background: linear-gradient(135deg,#EFF6FF 0%,#F0FFFE 100%);
    border-radius: 12px;
    padding: 18px 16px;
    border: 1px solid #D1E4F0;
    text-align: center;
    height: 100%;
    margin-bottom: 12px;
}
.feature-icon  { font-size: 2rem; margin-bottom: 6px; }
.feature-title { font-size: 0.95rem; font-weight: 700; color: #1E6F9F; margin-bottom: 4px; }
.feature-desc  { font-size: 0.82rem; color: #4A5568; line-height: 1.45; }

/* ══════════════════════════════════════════════
   TYPOGRAPHY
══════════════════════════════════════════════ */
.hero-title {
    font-size: 2.8rem; font-weight: 900; line-height: 1.1;
    background: linear-gradient(90deg,#1E6F9F,#2CBBB4);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-sub    { font-size: 1.1rem; color: #4A5568; margin-top: 8px; }
.hero-author { font-size: 0.9rem; color: #6B7280; font-style: italic; margin-top: 4px; }

.section-title {
    font-size: 1.25rem; font-weight: 700; color: #1A2332;
    margin: 22px 0 10px 0;
    padding-left: 12px;
    border-left: 4px solid #1E6F9F;
}
.subsection-title {
    font-size: 1rem; font-weight: 600; color: #1E6F9F; margin-bottom: 8px;
}

/* ══════════════════════════════════════════════
   BADGES
══════════════════════════════════════════════ */
.badge {
    display: inline-block;
    padding: 2px 9px; border-radius: 20px;
    font-size: 0.72rem; font-weight: 600; margin-right: 4px;
    background: #EFF6FF; color: #1E6F9F; border: 1px solid #BFDBFE;
}

/* ══════════════════════════════════════════════
   MAIN BUTTONS
══════════════════════════════════════════════ */
.stButton > button {
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: all 0.15s !important;
}
.stDownloadButton > button {
    background: linear-gradient(135deg,#1E6F9F,#2CBBB4) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

/* ══════════════════════════════════════════════
   FORM INPUTS
══════════════════════════════════════════════ */
.stSelectbox label, .stTextInput label, .stTextArea label,
.stSlider label, .stNumberInput label, .stRadio label,
.stCheckbox label {
    font-weight: 600 !important;
    color: #1A2332 !important;
    font-size: 0.88rem !important;
}

/* ══════════════════════════════════════════════
   TABS
══════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px; background: #EFF6FF; border-radius: 10px; padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px; font-weight: 600; color: #4A5568; padding: 6px 14px;
}
.stTabs [aria-selected="true"] {
    background: #1E6F9F !important; color: white !important;
}

/* ══════════════════════════════════════════════
   METRICS
══════════════════════════════════════════════ */
[data-testid="stMetric"] {
    background: #fff; border: 1px solid #D1E4F0;
    border-radius: 10px; padding: 12px 16px;
}
[data-testid="stMetricValue"] { color: #1E6F9F !important; font-weight: 700 !important; }

/* ══════════════════════════════════════════════
   EXPANDER
══════════════════════════════════════════════ */
.streamlit-expanderHeader {
    font-weight: 700 !important; color: #1A2332 !important;
    background: #F8FBFE !important; border-radius: 8px !important;
}

/* ══════════════════════════════════════════════
   FOOTER
══════════════════════════════════════════════ */
.sci-footer {
    text-align: center; padding: 16px;
    color: #9CA3AF; font-size: 0.78rem;
    border-top: 1px solid #E5E7EB; margin-top: 40px;
}

/* ══════════════════════════════════════════════
   HANDBOOK SPECIFIC
══════════════════════════════════════════════ */
.handbook-card {
    background: linear-gradient(135deg,#F0F9FF,#FAFFFE);
    border: 1px solid #BAE6FD;
    border-left: 5px solid #1E6F9F;
    border-radius: 10px;
    padding: 16px 18px;
    margin-bottom: 14px;
}
.handbook-rule {
    background: #FFFBEB; border-left: 5px solid #F59E0B;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
}
.handbook-tip {
    background: #F0FDF4; border-left: 5px solid #22C55E;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
}
.handbook-warn {
    background: #FFF5F5; border-left: 5px solid #EF4444;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)


def footer():
    st.markdown(
        f'<div class="sci-footer">{APP_NAME} v2.0 &nbsp;|&nbsp; {COPYRIGHT}'
        f'&nbsp;|&nbsp; {APP_AFFIL}</div>',
        unsafe_allow_html=True,
    )
