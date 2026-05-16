"""
SciFigure Studio v2 — Home Page
"""
import io
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from modules.style_engine import footer
from modules.utils import section_header


FEATURES = [
    ("🖌️", "Canvas Editor",           "Position text, shapes, arrows, and icons on a virtual canvas."),
    ("🖼️", "Graphical Abstract",      "Auto-generate structured graphical abstracts from your research fields."),
    ("📌", "Poster Builder",           "Create A0/A1 conference posters with themed PDF export."),
    ("🧪", "Protocol Builder",         "Visual step-by-step experimental protocols — 4 display styles."),
    ("🔗", "Pathway / Mechanism",      "Node-edge diagrams for signaling cascades and ML pipelines."),
    ("📅", "Timeline Builder",         "Gantt-style research and clinical trial timelines."),
    ("📝", "Caption Assistant",        "Rule-based auto-captions in 7 formats for any figure type."),
    ("📤", "Export Center",            "PNG, PDF, PPTX, DOCX, and ZIP — no external API needed."),
    ("📚", "Template Gallery",         "30+ ready-made templates across biomedical and AI domains."),
    ("📖", "Handbook",                 "Complete reference guide for publication-ready figure design."),
]

STATS = [("30+", "Templates"), ("60+", "Icons"), ("10", "Modules"), ("6", "Export Formats")]


def _make_demo_figure() -> bytes:
    """Branded demo figure shown on home page."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.5))
    fig.patch.set_facecolor("#F4F8FB")

    # Panel A: bar chart
    ax = axes[0]
    ax.set_facecolor("#F8FBFF")
    cats = ["ResNet", "VGG", "EfficientNet", "ViT", "Custom"]
    vals = [0.912, 0.874, 0.943, 0.961, 0.977]
    colors = ["#1E6F9F", "#2CBBB4", "#8B5CF6", "#38A169", "#D69E2E"]
    bars = ax.barh(cats, vals, color=colors, height=0.6)
    ax.set_xlim(0.82, 1.0)
    ax.set_xlabel("AUC", fontsize=9, color="#4A5568")
    ax.set_title("A  Model Comparison", fontsize=10, fontweight="bold", loc="left", color="#1A2332")
    ax.tick_params(labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    for bar, val in zip(bars, vals):
        ax.text(val + 0.002, bar.get_y() + bar.get_height()/2,
                f"{val:.3f}", va="center", fontsize=8, color="#1A2332")

    # Panel B: line plot
    ax2 = axes[1]
    ax2.set_facecolor("#F8FBFF")
    epochs = np.arange(1, 31)
    train_loss = 0.9 * np.exp(-0.12 * epochs) + 0.05 + np.random.default_rng(42).normal(0, 0.01, 30)
    val_loss   = 0.85 * np.exp(-0.10 * epochs) + 0.08 + np.random.default_rng(7).normal(0, 0.015, 30)
    ax2.plot(epochs, train_loss, color="#1E6F9F", lw=2, label="Train")
    ax2.plot(epochs, val_loss,   color="#2CBBB4", lw=2, ls="--", label="Val")
    ax2.set_xlabel("Epoch", fontsize=9, color="#4A5568")
    ax2.set_ylabel("Loss", fontsize=9, color="#4A5568")
    ax2.set_title("B  Training Curves", fontsize=10, fontweight="bold", loc="left", color="#1A2332")
    ax2.legend(fontsize=8, framealpha=0.5)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.tick_params(labelsize=8)

    # Panel C: confusion-matrix-style heatmap
    ax3 = axes[2]
    cm = np.array([[142, 8, 3], [6, 138, 9], [2, 5, 147]])
    im = ax3.imshow(cm, cmap="Blues", aspect="auto")
    ax3.set_xticks([0,1,2]); ax3.set_yticks([0,1,2])
    ax3.set_xticklabels(["COVID","Pneumonia","Normal"], fontsize=8, rotation=20)
    ax3.set_yticklabels(["COVID","Pneumonia","Normal"], fontsize=8)
    ax3.set_title("C  Confusion Matrix", fontsize=10, fontweight="bold", loc="left", color="#1A2332")
    for i in range(3):
        for j in range(3):
            ax3.text(j, i, str(cm[i,j]), ha="center", va="center",
                     fontsize=10, fontweight="bold",
                     color="white" if cm[i,j] > 120 else "#1A2332")

    plt.tight_layout(pad=1.2)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor="#F4F8FB")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def render():
    # Hero
    st.markdown("""
<div style="text-align:center;padding:36px 20px 28px;
            background:linear-gradient(135deg,#EFF6FF,#F0FFFE);
            border-radius:16px;margin-bottom:28px;border:1px solid #D1E4F0;">
    <div class="hero-title">SciFigure Studio</div>
    <div class="hero-sub">Publication-ready scientific visuals — figures, posters, protocols, and graphical abstracts.</div>
    <div class="hero-author">Dr Alok Tiwari &nbsp;·&nbsp; Goa Institute of Management, Goa, India</div>
</div>
""", unsafe_allow_html=True)

    # Demo figure
    section_header("📊 Sample Output — Multi-Panel Figure")
    st.caption("This is the kind of figure SciFigure Studio helps you build. Three panels generated with real matplotlib code.")
    demo_bytes = _make_demo_figure()
    st.image(demo_bytes, use_container_width=True)

    # Features grid
    section_header("✨ What's Inside")
    cols = st.columns(5)
    for i, (icon, title, desc) in enumerate(FEATURES):
        with cols[i % 5]:
            st.markdown(f"""
<div class="feature-card">
  <div class="feature-icon">{icon}</div>
  <div class="feature-title">{title}</div>
  <div class="feature-desc">{desc}</div>
</div>
""", unsafe_allow_html=True)

    # Stats
    section_header("📈 At a Glance")
    stat_cols = st.columns(4)
    for col, (num, label) in zip(stat_cols, STATS):
        with col:
            st.markdown(f"""
<div class="sci-card" style="text-align:center;padding:16px;">
  <div style="font-size:2rem;font-weight:900;color:#1E6F9F;">{num}</div>
  <div style="font-size:0.85rem;color:#6B7280;font-weight:500;">{label}</div>
</div>
""", unsafe_allow_html=True)

    # Quick start
    section_header("🚀 Where to Start")
    col_a, col_b, col_c = st.columns(3)
    guides = [
        ("🖌️ Build a figure", "Go to Canvas Editor → choose a preset → add objects → export PNG."),
        ("🖼️ Graphical abstract", "Go to Graphical Abstract → fill in your research fields → choose flow → download."),
        ("📖 Learn design rules", "Open the Handbook → it covers color, typography, DPI, journal requirements, and more."),
    ]
    for col, (title, text) in zip([col_a, col_b, col_c], guides):
        with col:
            st.markdown(f"""
<div class="sci-card">
  <div class="subsection-title">{title}</div>
  <div style="font-size:0.85rem;color:#4A5568;">{text}</div>
</div>
""", unsafe_allow_html=True)

    st.info("💡 **Tip:** No API keys, no logins, no internet needed after install. Everything runs locally.")
    footer()
