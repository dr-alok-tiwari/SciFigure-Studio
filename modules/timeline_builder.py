"""
SciFigure Studio v2 — Timeline Builder
Gantt-style timelines for research projects and clinical trials.
"""
import io
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from config import PALETTE_MAIN
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header, html_table

STATUS_COLORS = {
    "Done":        "#38A169",
    "In Progress": "#D69E2E",
    "Pending":     "#1E6F9F",
    "Delayed":     "#E53E3E",
}

TEMPLATES = {
    "Research Project (6 months)": [
        {"milestone": "Literature Review",  "date": "Month 1", "duration": "3 wks", "deliverable": "Annotated bibliography", "person": "PI",       "status": "Done"},
        {"milestone": "Proposal Writing",   "date": "Month 2", "duration": "3 wks", "deliverable": "Grant proposal",         "person": "PI",       "status": "Done"},
        {"milestone": "Data Collection",    "date": "Month 2", "duration": "6 wks", "deliverable": "Raw dataset",            "person": "RA",       "status": "In Progress"},
        {"milestone": "Data Analysis",      "date": "Month 4", "duration": "4 wks", "deliverable": "Analysis report",        "person": "Analyst",  "status": "Pending"},
        {"milestone": "Manuscript Writing", "date": "Month 5", "duration": "4 wks", "deliverable": "Draft manuscript",       "person": "PI",       "status": "Pending"},
        {"milestone": "Submission",         "date": "Month 6", "duration": "1 wk",  "deliverable": "Submitted paper",        "person": "PI",       "status": "Pending"},
    ],
    "Clinical Trial (Phase II)": [
        {"milestone": "Protocol Design",       "date": "Q1 2024", "duration": "8 wks",  "deliverable": "Trial protocol",       "person": "PI",    "status": "Done"},
        {"milestone": "Ethics Approval",       "date": "Q2 2024", "duration": "12 wks", "deliverable": "IRB approval",         "person": "PI",    "status": "Done"},
        {"milestone": "Patient Recruitment",   "date": "Q3 2024", "duration": "16 wks", "deliverable": "Enrolled cohort",      "person": "Coord.","status": "In Progress"},
        {"milestone": "Intervention",          "date": "Q1 2025", "duration": "24 wks", "deliverable": "Intervention data",    "person": "Team",  "status": "Pending"},
        {"milestone": "Follow-up",             "date": "Q3 2025", "duration": "12 wks", "deliverable": "Follow-up data",       "person": "Coord.","status": "Pending"},
        {"milestone": "Statistical Analysis",  "date": "Q4 2025", "duration": "8 wks",  "deliverable": "Final analysis",       "person": "Biostat","status": "Pending"},
    ],
    "ML/AI Development": [
        {"milestone": "Problem Framing",       "date": "Wk 1",  "duration": "1 wk",  "deliverable": "Problem statement",     "person": "PM",  "status": "Done"},
        {"milestone": "Data Collection",       "date": "Wk 2",  "duration": "2 wks", "deliverable": "Raw dataset",           "person": "DE",  "status": "Done"},
        {"milestone": "EDA & Preprocessing",   "date": "Wk 4",  "duration": "2 wks", "deliverable": "Clean feature set",     "person": "DS",  "status": "Done"},
        {"milestone": "Model Training",        "date": "Wk 6",  "duration": "3 wks", "deliverable": "Trained model",         "person": "DS",  "status": "In Progress"},
        {"milestone": "Evaluation",            "date": "Wk 9",  "duration": "1 wk",  "deliverable": "Evaluation report",     "person": "DS",  "status": "Pending"},
        {"milestone": "Deployment",            "date": "Wk 10", "duration": "2 wks", "deliverable": "Live API",              "person": "MLE", "status": "Pending"},
    ],
}


def _render_timeline(title: str, milestones: list) -> bytes:
    if not milestones:
        return b""
    n = len(milestones)
    fig_h = max(5, n * 0.85 + 2)
    fig, ax = plt.subplots(figsize=(14, fig_h))
    ax.set_xlim(0, 14); ax.set_ylim(0, fig_h)
    ax.axis("off")
    ax.set_facecolor("#F8FAFC"); fig.patch.set_facecolor("#F8FAFC")

    ax.text(7, fig_h - 0.4, title, ha="center", va="center",
            fontsize=13, fontweight="bold", color="#1A2332")

    label_col_w = 4.5
    ax.axvline(label_col_w, color="#D1E4F0", lw=1, ls="--")

    for i, ms in enumerate(milestones):
        y     = fig_h - 1.4 - i * 0.85
        col   = STATUS_COLORS.get(ms.get("status", "Pending"), "#1E6F9F")
        label = ms.get("milestone", f"Milestone {i+1}")
        date  = ms.get("date", "")
        dur   = ms.get("duration", "")
        deliv = ms.get("deliverable", "")
        pers  = ms.get("person", "")
        stat  = ms.get("status", "Pending")

        # Timeline dot
        ax.scatter(label_col_w + 0.15, y, s=120, color=col, zorder=5)
        # Horizontal rule
        ax.plot([label_col_w + 0.15, label_col_w + 0.15 + 1.5], [y, y],
                color=col, lw=2.5, solid_capstyle="round")

        # Labels
        ax.text(label_col_w - 0.2, y + 0.15, label,
                ha="right", va="bottom", fontsize=8.5,
                fontweight="bold", color="#1A2332")
        ax.text(label_col_w - 0.2, y - 0.18, f"{date} · {dur}",
                ha="right", va="top", fontsize=7, color="#6B7280")
        ax.text(label_col_w + 0.35, y + 0.14, deliv,
                ha="left", va="bottom", fontsize=7.5, color="#1A2332")
        ax.text(label_col_w + 0.35, y - 0.18, f"📌 {pers}",
                ha="left", va="top", fontsize=6.5, color="#6B7280")

        # Status badge
        badge_x = 12.5
        status_bg = col + "33"
        ax.text(badge_x, y, stat, ha="center", va="center", fontsize=7,
                fontweight="bold", color=col,
                bbox=dict(boxstyle="round,pad=0.3", facecolor=status_bg,
                          edgecolor=col, linewidth=0.8))

    # Legend
    legend_els = [mpatches.Patch(facecolor=c, label=s)
                  for s, c in STATUS_COLORS.items()]
    ax.legend(handles=legend_els, loc="lower right", fontsize=7,
              framealpha=0.85, ncol=4)

    plt.tight_layout(pad=0.4)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def render():
    ensure_dirs()
    section_header("📅 Timeline Builder",
                   "Create Gantt-style project timelines for research, trials, and AI development.")

    tab_tmpl, tab_custom = st.tabs(["📚 Templates", "✏️ Custom"])

    with tab_tmpl:
        tmpl_name = st.selectbox("Select Template", list(TEMPLATES.keys()), key="tl_tmpl")
        title_in  = st.text_input("Timeline Title", tmpl_name, key="tl_tmpl_title")
        milestones = TEMPLATES[tmpl_name]

        st.markdown("**Milestones**")
        st.markdown(html_table(milestones,
                               ["milestone", "date", "duration", "deliverable", "person", "status"]),
                    unsafe_allow_html=True)

        if st.button("🎨 Generate Timeline", type="primary", key="tl_tmpl_gen"):
            img = _render_timeline(title_in, milestones)
            st.image(img, caption=title_in, use_container_width=True)
            st.download_button("📥 Download PNG", img, "timeline.png",
                               "image/png", key="tl_tmpl_dl")

    with tab_custom:
        cust_title = st.text_input("Timeline Title", "My Research Timeline", key="tl_cust_title")
        if "tl_milestones" not in st.session_state:
            st.session_state["tl_milestones"] = []

        with st.form("tl_add_ms", clear_on_submit=True):
            mc1, mc2, mc3 = st.columns(3)
            m_ms   = mc1.text_input("Milestone", "Data Collection", key="tl_ms")
            m_date = mc2.text_input("Date / Period", "Jan 2025",    key="tl_date")
            m_dur  = mc3.text_input("Duration",  "4 weeks",         key="tl_dur")
            mc4, mc5, mc6 = st.columns(3)
            m_del  = mc4.text_input("Deliverable", "Dataset",       key="tl_del")
            m_pers = mc5.text_input("Responsible", "PI",            key="tl_pers")
            m_stat = mc6.selectbox("Status", list(STATUS_COLORS.keys()), key="tl_stat")
            if st.form_submit_button("➕ Add Milestone", use_container_width=True):
                st.session_state["tl_milestones"].append({
                    "milestone": m_ms, "date": m_date, "duration": m_dur,
                    "deliverable": m_del, "person": m_pers, "status": m_stat,
                })
                st.success(f"Added: {m_ms}")

        ms_list = st.session_state["tl_milestones"]
        if ms_list:
            st.markdown("**Your Milestones**")
            st.markdown(html_table(ms_list,
                                   ["milestone", "date", "duration", "deliverable", "person", "status"]),
                        unsafe_allow_html=True)
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("🗑️ Clear All", key="tl_clear"):
                    st.session_state["tl_milestones"] = []
                    st.rerun()
            with col_b:
                if st.button("🎨 Generate", type="primary", key="tl_cust_gen"):
                    img = _render_timeline(cust_title, ms_list)
                    st.image(img, caption=cust_title, use_container_width=True)
                    st.download_button("📥 Download PNG", img, "timeline_custom.png",
                                       "image/png", key="tl_cust_dl")

    footer()
