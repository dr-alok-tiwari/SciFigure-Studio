"""
SciFigure Studio v2 — Protocol Builder
Step-by-step experimental protocol visualiser.
"""
import io
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from config import PALETTE_MAIN
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header

SAMPLE_PROTOCOLS = [
    {
        "title": "Western Blot Protocol",
        "steps": [
            {"name": "Sample Preparation", "description": "Lyse cells in RIPA buffer on ice for 30 min", "duration": "45 min", "reagent": "RIPA buffer, protease inhibitors", "instrument": "Vortex, centrifuge", "output": "Cell lysate", "safety": "Keep on ice"},
            {"name": "Protein Quantification", "description": "BCA assay to normalise protein concentration", "duration": "30 min", "reagent": "BCA reagent, BSA standards", "instrument": "Spectrophotometer", "output": "Protein concentration", "safety": ""},
            {"name": "SDS-PAGE", "description": "Run 10–12% gel at 120V for 90 min", "duration": "90 min", "reagent": "Running buffer, loading dye", "instrument": "Electrophoresis system", "output": "Separated protein bands", "safety": "Electrical hazard"},
            {"name": "Transfer", "description": "Semi-dry transfer at 15V for 45 min", "duration": "45 min", "reagent": "Transfer buffer, methanol", "instrument": "Trans-Blot cell", "output": "Membrane", "safety": "Methanol fumes"},
            {"name": "Blocking", "description": "5% skim milk in TBST, 1 h at RT", "duration": "60 min", "reagent": "Skim milk, TBST", "instrument": "Rocker", "output": "Blocked membrane", "safety": ""},
            {"name": "Primary Antibody", "description": "Incubate overnight at 4°C", "duration": "Overnight", "reagent": "Primary antibody 1:1000", "instrument": "Rocker at 4°C", "output": "Target-bound membrane", "safety": ""},
            {"name": "Detection", "description": "HRP secondary + ECL chemiluminescence", "duration": "60 min", "reagent": "HRP secondary, ECL substrate", "instrument": "Imaging system", "output": "Band image", "safety": ""},
        ],
    },
    {
        "title": "RNA Extraction (TRIzol)",
        "steps": [
            {"name": "Homogenisation", "description": "Add TRIzol, pipette vigorously 10×", "duration": "10 min", "reagent": "TRIzol reagent", "instrument": "Pipette", "output": "Homogenate", "safety": "Fume hood required"},
            {"name": "Phase Separation", "description": "Add chloroform, shake 15 s, incubate 3 min", "duration": "15 min", "reagent": "Chloroform", "instrument": "Centrifuge 12,000×g", "output": "Aqueous phase", "safety": "Chloroform toxic"},
            {"name": "RNA Precipitation", "description": "Add isopropanol, incubate 10 min at RT", "duration": "15 min", "reagent": "Isopropanol", "instrument": "Centrifuge", "output": "RNA pellet", "safety": ""},
            {"name": "Washing", "description": "Wash pellet with 75% ethanol", "duration": "10 min", "reagent": "75% ethanol (DEPC water)", "instrument": "Centrifuge", "output": "Washed pellet", "safety": ""},
            {"name": "Resuspension", "description": "Air-dry 5–10 min, resuspend in DEPC water", "duration": "15 min", "reagent": "DEPC water", "instrument": "Nanodrop", "output": "RNA solution", "safety": "RNase-free conditions"},
        ],
    },
]

DISPLAY_MODES = ["Numbered Workflow", "Timeline Strip", "Step Table", "Compact Flowchart"]


def _render_protocol_figure(title: str, steps: list, mode: str) -> bytes:
    n  = len(steps)
    pal = PALETTE_MAIN

    if mode == "Numbered Workflow":
        fig_w = max(10, n * 2.2 + 1)
        fig, ax = plt.subplots(figsize=(fig_w, 4.5))
        ax.set_xlim(0, fig_w); ax.set_ylim(0, 4.5)
        ax.axis("off")
        ax.set_facecolor("#F8FAFC"); fig.patch.set_facecolor("#F8FAFC")
        ax.text(fig_w / 2, 4.25, title, ha="center", va="center",
                fontsize=11, fontweight="bold", color="#1A2332")
        bw, bh = 1.8, 2.2
        gap = (fig_w - n * bw) / (n + 1)
        for i, step in enumerate(steps):
            x0 = gap + i * (bw + gap)
            col = pal[i % len(pal)]
            p = FancyBboxPatch((x0, 1.0), bw, bh, boxstyle="round,pad=0.06",
                               facecolor=col, edgecolor="white", lw=2, alpha=0.93)
            ax.add_patch(p)
            ax.text(x0 + bw/2, 1.0 + bh - 0.22, f"{i+1}. {step['name'][:14]}",
                    ha="center", va="center", fontsize=7, color="white", fontweight="bold")
            ax.text(x0 + bw/2, 1.0 + bh/2,
                    step["description"][:30] + ("…" if len(step["description"]) > 30 else ""),
                    ha="center", va="center", fontsize=5.5, color="white", alpha=0.9,
                    wrap=True)
            ax.text(x0 + bw/2, 1.12,
                    step.get("duration", ""),
                    ha="center", va="center", fontsize=5.5, color="white", style="italic")
            if i < n - 1:
                ax.annotate("", xy=(x0 + bw + gap*0.4, 1.0 + bh/2),
                            xytext=(x0 + bw + 0.05, 1.0 + bh/2),
                            arrowprops=dict(arrowstyle="->", color="#1A2332", lw=1.5))

    elif mode == "Timeline Strip":
        fig, ax = plt.subplots(figsize=(13, 3.5))
        ax.set_xlim(0, 13); ax.set_ylim(0, 3.5)
        ax.axis("off"); ax.set_facecolor("#F8FAFC"); fig.patch.set_facecolor("#F8FAFC")
        ax.text(6.5, 3.3, title, ha="center", fontsize=11, fontweight="bold", color="#1A2332")
        ax.plot([0.5, 12.5], [1.75, 1.75], color="#D1E4F0", lw=3, solid_capstyle="round")
        x_step = 12 / (n + 1)
        for i, step in enumerate(steps):
            x  = 0.5 + (i + 1) * x_step
            col = pal[i % len(pal)]
            ax.scatter(x, 1.75, s=220, color=col, zorder=5)
            ax.text(x, 1.75, str(i+1), ha="center", va="center",
                    fontsize=8, color="white", fontweight="bold", zorder=6)
            if i % 2 == 0:
                ax.text(x, 2.1, step["name"][:16], ha="center", va="bottom",
                        fontsize=7.5, fontweight="bold", color="#1A2332")
                ax.text(x, 2.5, step.get("duration", ""), ha="center", va="bottom",
                        fontsize=6, color="#6B7280")
            else:
                ax.text(x, 1.4, step["name"][:16], ha="center", va="top",
                        fontsize=7.5, fontweight="bold", color="#1A2332")
                ax.text(x, 0.95, step.get("duration", ""), ha="center", va="top",
                        fontsize=6, color="#6B7280")

    elif mode == "Compact Flowchart":
        fig_h = n * 1.0 + 1.5
        fig, ax = plt.subplots(figsize=(9, fig_h))
        ax.set_xlim(0, 9); ax.set_ylim(0, fig_h)
        ax.axis("off"); ax.set_facecolor("#F8FAFC"); fig.patch.set_facecolor("#F8FAFC")
        ax.text(4.5, fig_h - 0.3, title, ha="center", va="center",
                fontsize=11, fontweight="bold", color="#1A2332")
        bw, bh = 6, 0.65
        x0 = 1.5
        for i, step in enumerate(steps):
            y0 = fig_h - 1.1 - i * (bh + 0.35)
            col = pal[i % len(pal)]
            p = FancyBboxPatch((x0, y0), bw, bh, boxstyle="round,pad=0.04",
                               facecolor=col, edgecolor="white", lw=1.5)
            ax.add_patch(p)
            ax.text(x0 + 0.3, y0 + bh/2 + 0.12, f"{i+1}. {step['name']}",
                    va="center", fontsize=8.5, color="white", fontweight="bold")
            ax.text(x0 + 0.3, y0 + bh/2 - 0.17,
                    step["description"][:55] + ("…" if len(step["description"]) > 55 else ""),
                    va="center", fontsize=6, color="white", alpha=0.88)
            if i < n - 1:
                ax.annotate("", xy=(x0 + bw/2, y0 - 0.33),
                            xytext=(x0 + bw/2, y0 - 0.02),
                            arrowprops=dict(arrowstyle="->", color="#1A2332", lw=1.2))

    else:  # Step Table
        fig, ax = plt.subplots(figsize=(13, max(4, n * 0.55 + 1.5)))
        ax.axis("off")
        ax.set_facecolor("#F8FAFC"); fig.patch.set_facecolor("#F8FAFC")
        ax.text(0.5, 0.97, title, ha="center", va="center", transform=ax.transAxes,
                fontsize=11, fontweight="bold", color="#1A2332")
        col_labels = ["#", "Step Name", "Description", "Duration", "Reagent", "Output"]
        data = [[str(i+1), s["name"], s["description"][:40],
                 s.get("duration",""), s.get("reagent","")[:30], s.get("output","")]
                for i, s in enumerate(steps)]
        tbl = ax.table(cellText=data, colLabels=col_labels,
                       loc="center", cellLoc="left")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.5)
        tbl.scale(1, 1.6)
        for (row, col2), cell in tbl.get_celld().items():
            if row == 0:
                cell.set_facecolor("#1E6F9F")
                cell.set_text_props(color="white", fontweight="bold")
            elif row % 2 == 0:
                cell.set_facecolor("#EFF6FF")
            cell.set_edgecolor("#D1E4F0")

    plt.tight_layout(pad=0.4)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def render():
    ensure_dirs()
    section_header("🧪 Protocol Builder",
                   "Design visual, step-by-step experimental protocols. Export as image or Word document.")

    if "proto_steps" not in st.session_state:
        st.session_state["proto_steps"] = []

    col_title, col_sample = st.columns([3, 2])
    with col_title:
        proto_title = st.text_input("Protocol Title", "My Experimental Protocol", key="proto_title")
    with col_sample:
        sample_choice = st.selectbox("Load Sample Protocol",
                                     ["— Start from scratch —"] + [p["title"] for p in SAMPLE_PROTOCOLS],
                                     key="proto_sample")

    if sample_choice != "— Start from scratch —":
        if st.button("📂 Load Sample", key="proto_load"):
            matched = next((p for p in SAMPLE_PROTOCOLS if p["title"] == sample_choice), None)
            if matched:
                st.session_state["proto_steps"] = list(matched["steps"])
                st.success(f"Loaded: **{sample_choice}** ({len(matched['steps'])} steps)")

    # Add step form
    with st.expander("➕ Add New Step", expanded=len(st.session_state["proto_steps"]) == 0):
        with st.form("add_proto_step", clear_on_submit=True):
            r1, r2 = st.columns(2)
            with r1:
                s_name = r1.text_input("Step Name", "Cell Lysis", key="ps_name")
                s_desc = st.text_area("Description", "Lyse cells in RIPA buffer", height=60, key="ps_desc")
                s_dur  = st.text_input("Duration", "30 min", key="ps_dur")
            with r2:
                s_reagent = r2.text_input("Reagent / Material", "RIPA buffer", key="ps_reagent")
                s_instr   = st.text_input("Instrument", "Vortex", key="ps_instr")
                s_output  = st.text_input("Expected Output", "Cell lysate", key="ps_output")
                s_safety  = st.text_input("Safety Note (optional)", "", key="ps_safety")
            if st.form_submit_button("➕ Add Step", use_container_width=True, type="primary"):
                st.session_state["proto_steps"].append({
                    "name": s_name, "description": s_desc, "duration": s_dur,
                    "reagent": s_reagent, "instrument": s_instr,
                    "output": s_output, "safety": s_safety,
                })
                st.success(f"Added step: **{s_name}**")

    # List current steps
    steps = st.session_state["proto_steps"]
    if steps:
        st.markdown(f'<div class="subsection-title">📋 Steps ({len(steps)})</div>',
                    unsafe_allow_html=True)
        for idx, step in enumerate(steps):
            c1, c2 = st.columns([5, 1])
            with c1:
                with st.expander(f"Step {idx+1}: {step['name']}", expanded=False):
                    st.markdown(f"**Description:** {step['description']}")
                    st.markdown(f"**Duration:** {step['duration']} &nbsp;|&nbsp; "
                                f"**Reagent:** {step['reagent']} &nbsp;|&nbsp; "
                                f"**Output:** {step['output']}")
                    if step.get("safety"):
                        st.warning(f"⚠️ {step['safety']}")
            with c2:
                if st.button("🗑️", key=f"del_step_{idx}"):
                    steps.pop(idx); st.rerun()

        # Generate
        display_mode = st.selectbox("Visual Style", DISPLAY_MODES, key="proto_display")
        col_gen, col_clr = st.columns(2)
        with col_gen:
            if st.button("🎨 Generate Protocol Visual", type="primary", key="proto_gen"):
                img = _render_protocol_figure(proto_title, steps, display_mode)
                st.image(img, caption=proto_title, use_container_width=True)
                st.download_button("📥 Download PNG", img, "protocol.png",
                                   "image/png", key="proto_dl_png")
        with col_clr:
            if st.button("🗑️ Clear All Steps", key="proto_clear"):
                st.session_state["proto_steps"] = []
                st.rerun()

    footer()
