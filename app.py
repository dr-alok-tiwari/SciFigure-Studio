"""
SciFigure Studio v2 — Main Application
Author: Dr Alok Tiwari, Goa Institute of Management, Goa, India
Educational and research-use prototype. Not affiliated with BioRender.
"""

import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="SciFigure Studio",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "**SciFigure Studio v2.0**\n\n"
            "Author: Dr Alok Tiwari\n"
            "Goa Institute of Management, Goa, India\n\n"
            "Educational and research-use prototype. "
            "Not affiliated with BioRender or any commercial platform."
        ),
    }
)

# Bootstrap
import os, sys
sys.path.insert(0, str(Path(__file__).parent))
from modules.utils import ensure_dirs
from modules.style_engine import inject_global_css

ensure_dirs()
inject_global_css()

# ── Navigation ────────────────────────────────────────────────────────
NAV = {
    "🏠  Home":                       "home",
    "🖌️  Canvas Editor":             "canvas_editor",
    "🖼️  Graphical Abstract":        "graphical_abstract",
    "📌  Poster Builder":             "poster_builder",
    "🧪  Protocol Builder":           "protocol_builder",
    "🔗  Pathway Builder":            "pathway_builder",
    "📅  Timeline Builder":           "timeline_builder",
    "📝  Caption Assistant":          "caption_assistant",
    "📤  Export Center":              "export_tools",
    "📖  Handbook":                   "handbook",
}

# ── Sidebar ───────────────────────────────────────────────────────────
with st.sidebar:
    # Brand block — left-aligned
    st.markdown("""
<div style="padding:16px 14px 10px 14px;">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:3px;">
    <span style="font-size:1.55rem;line-height:1;">🔬</span>
    <span style="font-size:1.0rem;font-weight:800;color:#E8F2FA;
                 letter-spacing:0.3px;line-height:1.2;">SciFigure Studio</span>
  </div>
  <div style="font-size:0.7rem;color:#6A8DAA;padding-left:2px;">
    v2.0 &nbsp;·&nbsp; Dr Alok Tiwari
  </div>
</div>
""", unsafe_allow_html=True)

    st.markdown(
        "<hr style='border:none;border-top:1px solid #263A52;margin:4px 0 8px;'>",
        unsafe_allow_html=True
    )

    if "page" not in st.session_state:
        st.session_state["page"] = "home"

    for label, key in NAV.items():
        if st.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state["page"] = key
            st.rerun()

    st.markdown(
        "<hr style='border:none;border-top:1px solid #263A52;margin:8px 0 6px;'>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<div style='font-size:0.68rem;color:#5A7A96;padding:0 2px 10px 2px;"
        "line-height:1.65;text-align:left;'>"
        "© Dr Alok Tiwari<br>"
        "Goa Institute of Management<br>"
        "<span style='color:#3A5A76;'>Educational prototype only</span></div>",
        unsafe_allow_html=True
    )

# ── Page routing ──────────────────────────────────────────────────────
page = st.session_state.get("page", "home")

if page == "home":
    from modules.home import render; render()
elif page == "canvas_editor":
    from modules.canvas_editor import render; render()
elif page == "graphical_abstract":
    from modules.graphical_abstract import render; render()
elif page == "poster_builder":
    from modules.poster_builder import render; render()
elif page == "protocol_builder":
    from modules.protocol_builder import render; render()
elif page == "pathway_builder":
    from modules.pathway_builder import render; render()
elif page == "timeline_builder":
    from modules.timeline_builder import render; render()
elif page == "caption_assistant":
    from modules.caption_assistant import render; render()
elif page == "export_tools":
    from modules.export_tools import render; render()
elif page == "handbook":
    from modules.handbook import render; render()
else:
    st.error(f"Unknown page: '{page}'. Use the sidebar to navigate.")
