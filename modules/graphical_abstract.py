"""
SciFigure Studio v2 — Graphical Abstract Builder
"""
import io
import math
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from config import PALETTE_MAIN
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header

FLOW_STYLES = [
    "Left → Right",
    "Top → Bottom",
    "Circular",
    "Problem → Method → Result",
]

DOMAINS = [
    "Biomedical / Life Sciences", "Healthcare Analytics",
    "Artificial Intelligence / ML", "Clinical Research",
    "Pharmacology", "Epidemiology", "Neuroscience",
    "Computational Biology", "Data Science / Statistics", "Other",
]


def _build_abstract_figure(fields: dict, flow: str) -> bytes:
    palette = PALETTE_MAIN[:5]
    labels   = ["Objective", "Dataset", "Method", "Finding", "Implication"]
    contents = [
        fields.get("objective",   "Study Objective"),
        fields.get("dataset",     "Study Population"),
        fields.get("method",      "Methodology"),
        fields.get("finding",     "Key Finding"),
        fields.get("implication", "Implication"),
    ]
    icons = ["🎯", "📊", "⚙", "✔", "💡"]   # ASCII-safe subset

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.set_xlim(0, 11); ax.set_ylim(0, 4.5)
    ax.axis("off")
    ax.set_facecolor("#F0F6FB"); fig.patch.set_facecolor("#F0F6FB")

    if flow in ("Left → Right", "Problem → Method → Result"):
        n = len(labels)
        bw, bh = 1.8, 1.9
        gap = (11 - n * bw) / (n + 1)
        for i, (lbl, con, col) in enumerate(zip(labels, contents, palette)):
            x0 = gap + i * (bw + gap); y0 = 1.2
            p = FancyBboxPatch((x0, y0), bw, bh, boxstyle="round,pad=0.06",
                               facecolor=col, edgecolor="white", lw=1.8, alpha=0.93)
            ax.add_patch(p)
            ax.text(x0 + bw/2, y0 + bh - 0.28, lbl,
                    ha="center", va="center", fontsize=7.5,
                    color="white", fontweight="bold")
            wrapped = con[:24] + ("…" if len(con) > 24 else "")
            ax.text(x0 + bw/2, y0 + bh/2 - 0.1, wrapped,
                    ha="center", va="center", fontsize=5.5, color="white", alpha=0.9)
            if i < n - 1:
                ax.annotate("", xy=(x0 + bw + gap * 0.42, y0 + bh/2),
                            xytext=(x0 + bw + 0.05, y0 + bh/2),
                            arrowprops=dict(arrowstyle="->", color="#1A2332", lw=1.5))

    elif flow == "Top → Bottom":
        n = min(len(labels), 5)
        bw, bh = 5, 0.6
        x0 = 3
        for i in range(n):
            y0 = 4.0 - i * 0.72
            p = FancyBboxPatch((x0, y0), bw, bh, boxstyle="round,pad=0.04",
                               facecolor=palette[i], edgecolor="white", lw=1.5)
            ax.add_patch(p)
            ax.text(x0 + 0.35, y0 + bh/2 + 0.12, labels[i],
                    fontsize=8, va="center", color="white", fontweight="bold")
            ax.text(x0 + 0.35, y0 + bh/2 - 0.16,
                    contents[i][:42] + ("…" if len(contents[i]) > 42 else ""),
                    fontsize=5.5, va="center", color="white", alpha=0.88)
            if i < n - 1:
                ax.annotate("", xy=(x0 + bw/2, y0 - 0.1),
                            xytext=(x0 + bw/2, y0 - 0.01),
                            arrowprops=dict(arrowstyle="->", color="#1A2332", lw=1.2))

    elif flow == "Circular":
        cx, cy, r = 5.5, 2.25, 1.7
        n = len(labels)
        angles = [2 * math.pi * i / n - math.pi / 2 for i in range(n)]
        for i, (lbl, col, ang) in enumerate(zip(labels, palette, angles)):
            bx = cx + r * math.cos(ang)
            by = cy + r * math.sin(ang)
            circ = mpatches.Circle((bx, by), 0.7,
                                   facecolor=col, edgecolor="white", lw=2)
            ax.add_patch(circ)
            ax.text(bx, by + 0.12, lbl, fontsize=6.5, ha="center",
                    va="center", color="white", fontweight="bold")
            ax.text(bx, by - 0.2,
                    contents[i][:15] + ("…" if len(contents[i]) > 15 else ""),
                    fontsize=5, ha="center", va="center", color="white", alpha=0.9)
            next_ang = angles[(i + 1) % n]
            ax.annotate("",
                xy=(cx + (r - 0.72) * math.cos(next_ang),
                    cy + (r - 0.72) * math.sin(next_ang)),
                xytext=(bx + 0.70 * math.cos(next_ang),
                        by + 0.70 * math.sin(next_ang)),
                arrowprops=dict(arrowstyle="->", color="#1A2332", lw=1, alpha=0.6))
        ax.text(cx, cy, fields.get("topic", "Research\nTopic"),
                ha="center", va="center", fontsize=8,
                color="#1A2332", fontweight="bold")

    # Title + domain footer
    ax.text(5.5, 4.3, fields.get("topic", "Graphical Abstract"),
            ha="center", va="center", fontsize=11, fontweight="bold", color="#1A2332")
    ax.text(5.5, 0.22, f"Domain: {fields.get('domain', '—')}",
            ha="center", va="center", fontsize=7, color="#6B7280", style="italic")

    plt.tight_layout(pad=0.3)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def _generate_caption(fields: dict) -> str:
    topic   = fields.get("topic",       "the study")
    domain  = fields.get("domain",      "biomedical research")
    method  = fields.get("method",      "the proposed approach")
    finding = fields.get("finding",     "notable results")
    impl    = fields.get("implication", "important implications")
    return (
        f"**Graphical Abstract — {topic}**\n\n"
        f"This visual summary presents a {domain} study. {method} was applied "
        f"to investigate {topic}. The analysis demonstrated {finding}. "
        f"These results carry {impl} for the field and are presented here "
        f"in a structured flow format to support rapid reader comprehension."
    )


def render():
    ensure_dirs()
    section_header("🖼️ Graphical Abstract Builder",
                   "Fill in your research details and auto-generate a structured visual summary.")

    with st.form("ga_form"):
        st.markdown("**📝 Research Content**")
        c1, c2 = st.columns(2)
        with c1:
            topic  = st.text_input("Paper Title / Topic",
                                   "AI-Based COVID-19 Detection from Chest X-Rays", key="ga_topic")
            domain = st.selectbox("Research Domain", DOMAINS, key="ga_domain")
            dataset = st.text_area("Dataset / Study Population",
                                   "3,886 chest X-rays (COVID-19, pneumonia, normal)",
                                   height=60, key="ga_dataset")
            method  = st.text_area("Methodology",
                                   "ResNet-50 transfer learning; 5-fold cross-validation",
                                   height=60, key="ga_method")
        with c2:
            objective   = st.text_area("Study Objective",
                                       "Develop a DL screening model for COVID-19",
                                       height=60, key="ga_obj")
            finding     = st.text_area("Key Finding",
                                       "AUC = 0.977, accuracy = 94.3%, sensitivity = 93.1%",
                                       height=60, key="ga_finding")
            implication = st.text_area("Implication / So What?",
                                       "Supports rapid triage in resource-limited settings",
                                       height=60, key="ga_impl")
            flow = st.selectbox("Visual Flow Style", FLOW_STYLES, key="ga_flow")

        submitted = st.form_submit_button("🎨 Generate Graphical Abstract",
                                          type="primary", use_container_width=True)

    if submitted:
        # Store under keys that don't collide with any widget key=
        st.session_state["_ga_fields"] = {
            "topic": topic, "domain": domain, "dataset": dataset,
            "method": method, "objective": objective,
            "finding": finding, "implication": implication,
        }
        # Store flow value separately — never use same key as the widget key="ga_flow"
        st.session_state["_ga_flow_val"] = flow

    fields = st.session_state.get("_ga_fields")
    if fields:
        img = _build_abstract_figure(fields, st.session_state.get("_ga_flow_val", "Left → Right"))
        st.markdown('<div class="subsection-title">👁️ Preview</div>', unsafe_allow_html=True)
        st.image(img, caption="Graphical Abstract Preview", use_container_width=True)

        dl1, dl2 = st.columns(2)
        with dl1:
            st.download_button("📥 Download PNG", img,
                               "graphical_abstract.png", "image/png", key="ga_dl_png")
        with dl2:
            cap = _generate_caption(fields)
            st.download_button("📄 Download Caption (.txt)", cap.encode(),
                               "abstract_caption.txt", "text/plain", key="ga_dl_cap")

        st.markdown('<div class="subsection-title">📝 Auto-Generated Caption</div>',
                    unsafe_allow_html=True)
        st.markdown(cap)

    footer()
