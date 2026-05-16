"""
SciFigure Studio v2 — Canvas Editor
Builds scientific figures by stacking objects on a matplotlib canvas.
"""
import io
import json
import math
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from config import CANVAS_PRESETS, PALETTE_MAIN
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header

OBJECT_TYPES = [
    "Text", "Heading", "Rectangle", "Ellipse",
    "Arrow →", "Arrow ↓", "Arrow ↑", "Arrow ←",
    "Icon / Emoji", "Label Tag", "Legend Swatch",
]


def _state():
    defaults = {
        "canvas_objects": [],
        "canvas_preset":  "Manuscript Figure – Double Column (174 mm)",
        "canvas_bg":      "#FFFFFF",
        "canvas_grid":    False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _render(objects, width, height, bg, grid) -> bytes:
    fig, ax = plt.subplots(figsize=(width / 100, height / 100), dpi=100)
    ax.set_xlim(0, width); ax.set_ylim(0, height)
    ax.invert_yaxis(); ax.axis("off")
    ax.set_facecolor(bg); fig.patch.set_facecolor(bg)

    if grid:
        for gx in range(0, width, 50):
            ax.axvline(gx, color="#DDDDDD", lw=0.4, zorder=0)
        for gy in range(0, height, 50):
            ax.axhline(gy, color="#DDDDDD", lw=0.4, zorder=0)

    for obj in objects:
        x, y   = obj.get("x", 50),     obj.get("y", 50)
        w, h   = obj.get("w", 140),     obj.get("h", 44)
        col    = obj.get("color",  "#1E6F9F")
        tcol   = obj.get("tcol",   "#1A2332")
        bcol   = obj.get("bcol",   "#1A2332")
        bw     = obj.get("bw",     1.2)
        alpha  = obj.get("alpha",  1.0)
        fs     = obj.get("fs",     11)
        text   = obj.get("text",   "")
        otype  = obj.get("type",   "Text")

        if otype == "Rectangle":
            p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=2",
                               lw=bw, edgecolor=bcol, facecolor=col, alpha=alpha)
            ax.add_patch(p)
            if text:
                ax.text(x + w/2, y + h/2, text, ha="center", va="center",
                        fontsize=fs, color=tcol, fontweight="bold")

        elif otype == "Ellipse":
            e = mpatches.Ellipse((x + w/2, y + h/2), w, h,
                                  lw=bw, edgecolor=bcol, facecolor=col, alpha=alpha)
            ax.add_patch(e)
            if text:
                ax.text(x + w/2, y + h/2, text, ha="center", va="center",
                        fontsize=fs, color=tcol)

        elif otype == "Heading":
            ax.text(x, y, text, fontsize=fs + 4, color=col, fontweight="bold", va="top")

        elif otype == "Text":
            ax.text(x, y, text, fontsize=fs, color=col, va="top")

        elif otype == "Label Tag":
            p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=3",
                               lw=0, facecolor=col, alpha=0.85)
            ax.add_patch(p)
            ax.text(x + w/2, y + h/2, text, ha="center", va="center",
                    fontsize=fs - 1, color="#FFFFFF", fontweight="bold")

        elif otype in ("Arrow →", "Arrow ←", "Arrow ↓", "Arrow ↑"):
            dirs = {"Arrow →": ((x,y+h/2),(x+w,y+h/2)),
                    "Arrow ←": ((x+w,y+h/2),(x,y+h/2)),
                    "Arrow ↓": ((x+w/2,y),(x+w/2,y+h)),
                    "Arrow ↑": ((x+w/2,y+h),(x+w/2,y))}
            src, dst = dirs[otype]
            ax.annotate("", xy=dst, xytext=src,
                        arrowprops=dict(arrowstyle="->", color=col, lw=bw + 0.5))
            if text:
                mx, my = (src[0]+dst[0])/2, (src[1]+dst[1])/2
                ax.text(mx + 4, my - 8, text, fontsize=fs - 1, color=col)

        elif otype == "Icon / Emoji":
            sym = obj.get("symbol", "🔬")
            ax.text(x, y, sym, fontsize=obj.get("icon_size", 28), va="top")
            if text:
                ax.text(x, y + obj.get("icon_size", 28) + 4, text,
                        ha="left", fontsize=fs - 1, color="#1A2332")

        elif otype == "Legend Swatch":
            items = obj.get("items", [{"label": "Group A", "color": "#1E6F9F"},
                                       {"label": "Group B", "color": "#2CBBB4"}])
            for li, item in enumerate(items):
                r = mpatches.Rectangle((x + 2, y + li * 18), 14, 12,
                                       facecolor=item["color"], edgecolor="gray")
                ax.add_patch(r)
                ax.text(x + 20, y + li * 18 + 6, item["label"],
                        va="center", fontsize=fs - 1, color="#1A2332")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor=bg)
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def render():
    ensure_dirs()
    _state()
    section_header("🖌️ Canvas Editor",
                   "Place text, shapes, arrows, and icons on a scaled canvas.")

    # ── Settings ────────────────────────────────────────────────────
    with st.expander("⚙️ Canvas Settings", expanded=False):
        col_p, col_bg, col_gr = st.columns([3, 1, 1])
        with col_p:
            preset = st.selectbox("Size Preset", list(CANVAS_PRESETS.keys()),
                                  index=1, key="ce_preset")
        with col_bg:
            bg = st.color_picker("Background", "#FFFFFF", key="ce_bg")
        with col_gr:
            grid = st.checkbox("Grid", False, key="ce_grid")

    preset_val = CANVAS_PRESETS[preset]
    if preset_val is None:
        cc1, cc2 = st.columns(2)
        cw = cc1.number_input("Width (px)", 200, 2000, 760, key="ce_cw")
        ch = cc2.number_input("Height (px)", 200, 2000, 570, key="ce_ch")
    else:
        cw, ch = preset_val

    st.caption(f"Canvas: **{cw} × {ch} px**")

    # ── Add Object ──────────────────────────────────────────────────
    st.markdown('<div class="subsection-title">➕ Add Object</div>', unsafe_allow_html=True)
    with st.form("ce_add_form", clear_on_submit=True):
        r1a, r1b, r1c = st.columns(3)
        otype  = r1a.selectbox("Type", OBJECT_TYPES, key="ce_type")
        text   = r1b.text_input("Text / Label", "Label", key="ce_text")
        color  = r1c.color_picker("Color", "#1E6F9F", key="ce_col")

        r2a, r2b, r2c, r2d = st.columns(4)
        ox = r2a.number_input("X", 0, cw, 60, key="ce_x")
        oy = r2b.number_input("Y", 0, ch, 60, key="ce_y")
        ow = r2c.number_input("Width", 10, cw, 150, key="ce_w")
        oh = r2d.number_input("Height", 10, ch, 44, key="ce_h")

        r3a, r3b, r3c = st.columns(3)
        fs    = r3a.slider("Font size", 7, 36, 11, key="ce_fs")
        alpha = r3b.slider("Opacity", 0.1, 1.0, 1.0, 0.05, key="ce_alpha")
        tcol  = r3c.color_picker("Text Color", "#1A2332", key="ce_tcol")

        symbol = ""
        if otype == "Icon / Emoji":
            symbol = st.text_input("Emoji / Symbol", "🔬", key="ce_sym")

        if st.form_submit_button("➕ Add to Canvas", use_container_width=True, type="primary"):
            st.session_state["canvas_objects"].append({
                "type": otype, "text": text,
                "color": color, "tcol": tcol, "bcol": "#1A2332",
                "bw": 1.5, "x": ox, "y": oy, "w": ow, "h": oh,
                "fs": fs, "alpha": alpha,
                "symbol": symbol or "🔬", "icon_size": fs * 2,
            })
            st.success(f"Added **{otype}**: '{text}'")

    # ── Objects list ────────────────────────────────────────────────
    objects = st.session_state["canvas_objects"]
    if objects:
        st.markdown(f'<div class="subsection-title">📋 Objects on Canvas ({len(objects)})</div>',
                    unsafe_allow_html=True)
        for idx, obj in enumerate(objects):
            label = f"[{idx+1}] {obj['type']} — {str(obj.get('text',''))[:28]}"
            with st.expander(label, expanded=False):
                ec1, ec2, ec3 = st.columns([4, 2, 1])
                with ec1:
                    new_text = st.text_input("Text", obj.get("text", ""),
                                             key=f"ce_et_{idx}")
                    objects[idx]["text"] = new_text
                with ec2:
                    nx = st.number_input("X", 0, cw, int(obj.get("x", 60)),
                                         key=f"ce_ex_{idx}")
                    ny = st.number_input("Y", 0, ch, int(obj.get("y", 60)),
                                         key=f"ce_ey_{idx}")
                    objects[idx]["x"] = nx
                    objects[idx]["y"] = ny
                with ec3:
                    st.write("")
                    if st.button("🗑️", key=f"ce_del_{idx}"):
                        objects.pop(idx); st.rerun()
                    if idx > 0 and st.button("⬆", key=f"ce_up_{idx}"):
                        objects[idx-1], objects[idx] = objects[idx], objects[idx-1]
                        st.rerun()

    # ── Preview ──────────────────────────────────────────────────────
    st.markdown('<div class="subsection-title">👁️ Preview</div>', unsafe_allow_html=True)
    prev_col, ctrl_col = st.columns([4, 1])

    with ctrl_col:
        st.write("**Actions**")
        proj_name = st.text_input("Project name", "my_figure", key="ce_proj")
        if st.button("🗑️ Clear All", key="ce_clear"):
            st.session_state["canvas_objects"] = []; st.rerun()
        if st.button("🔄 Refresh", key="ce_refresh"):
            st.rerun()

    with prev_col:
        img = _render(objects, cw, ch, bg, grid)
        st.image(img, caption=f"Preview — {cw}×{ch} px", use_container_width=True)
        st.download_button("📥 Export PNG", img,
                           f"{proj_name}.png", "image/png", key="ce_dl")

    # ── Save / Load ───────────────────────────────────────────────────
    st.markdown("---")
    col_save, col_load = st.columns(2)
    with col_save:
        st.markdown("**💾 Save Project**")
        proj = {"name": proj_name, "preset": preset,
                "cw": cw, "ch": ch, "bg": bg, "grid": grid,
                "objects": objects}
        st.download_button("⬇️ Download JSON", json.dumps(proj, indent=2).encode(),
                           f"{proj_name}.json", "application/json", key="ce_dl_json")
    with col_load:
        st.markdown("**📂 Load Project**")
        up = st.file_uploader("Upload JSON", type=["json"], key="ce_upload")
        if up:
            try:
                proj = json.load(up)
                st.session_state["canvas_objects"] = proj.get("objects", [])
                st.success(f"Loaded: {proj.get('name','Untitled')} "
                           f"({len(st.session_state['canvas_objects'])} objects)")
                st.rerun()
            except Exception as e:
                st.error(f"Load failed: {e}")

    footer()
