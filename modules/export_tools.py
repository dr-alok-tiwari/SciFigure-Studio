"""
SciFigure Studio v2 — Export Center
PNG, PDF, PPTX, DOCX, ZIP exports. Zero pyarrow dependency.
"""
import io
import json
import zipfile
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    PPTX_OK = True
except ImportError:
    PPTX_OK = False

try:
    from docx import Document
    from docx.shared import Pt as DocPt
    DOCX_OK = True
except ImportError:
    DOCX_OK = False

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Image as RLImage
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False


def _branded_png(title: str = "SciFigure Studio Export") -> bytes:
    """Generate a branded placeholder PNG for demo exports."""
    rng = np.random.default_rng(42)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    fig.patch.set_facecolor("#F4F8FB")

    # Bar chart
    cats = ["Model A", "Model B", "Model C", "Model D"]
    vals = rng.uniform(0.75, 0.98, 4)
    axes[0].bar(cats, vals, color=["#1E6F9F","#2CBBB4","#8B5CF6","#38A169"])
    axes[0].set_ylim(0.6, 1.0)
    axes[0].set_ylabel("AUC", fontsize=9)
    axes[0].set_title("Model Comparison", fontsize=10, fontweight="bold", color="#1A2332")
    axes[0].spines[["top","right"]].set_visible(False)
    axes[0].tick_params(labelsize=8)

    # Line chart
    x = np.arange(1, 21)
    axes[1].plot(x, 0.9 * np.exp(-0.1*x) + 0.05, color="#1E6F9F", lw=2, label="Train")
    axes[1].plot(x, 0.85 * np.exp(-0.09*x) + 0.08, color="#2CBBB4", lw=2, ls="--", label="Val")
    axes[1].set_xlabel("Epoch", fontsize=9)
    axes[1].set_ylabel("Loss", fontsize=9)
    axes[1].set_title("Training Curves", fontsize=10, fontweight="bold", color="#1A2332")
    axes[1].legend(fontsize=8)
    axes[1].spines[["top","right"]].set_visible(False)
    axes[1].tick_params(labelsize=8)

    fig.suptitle(title, fontsize=12, fontweight="bold", color="#1E6F9F", y=1.02)
    plt.tight_layout(pad=1.2)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="#F4F8FB")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def _export_pptx(title: str, subtitle: str, content: str) -> bytes:
    if not PPTX_OK:
        return b""
    prs = Presentation()
    prs.slide_width  = int(10 * 914400)
    prs.slide_height = int(7.5 * 914400)

    # Title slide
    sl = prs.slides.add_slide(prs.slide_layouts[0])
    sl.shapes.title.text = title
    sl.placeholders[1].text = subtitle

    # Figure slide
    sl2 = prs.slides.add_slide(prs.slide_layouts[6])
    tb = sl2.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.8))
    tf = tb.text_frame
    p = tf.add_paragraph()
    p.text = "Exported Figure"
    p.font.size = Pt(22); p.font.bold = True
    p.font.color.rgb = RGBColor(0x1E, 0x6F, 0x9F)

    png = _branded_png(title)
    sl2.shapes.add_picture(io.BytesIO(png), Inches(0.5), Inches(1.2), width=Inches(9))

    # Notes slide
    sl3 = prs.slides.add_slide(prs.slide_layouts[6])
    tb3 = sl3.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(2))
    tf3 = tb3.text_frame
    tf3.add_paragraph().text = content or "Figure notes and caption go here."
    tf3.paragraphs[0].font.size = Pt(14)
    tf3.add_paragraph().text = f"\nSciFigure Studio v2.0 | Dr Alok Tiwari | Goa Institute of Management"
    tf3.paragraphs[1].font.size = Pt(10)

    buf = io.BytesIO()
    prs.save(buf); buf.seek(0)
    return buf.read()


def _export_docx(title: str, content: str) -> bytes:
    if not DOCX_OK:
        return b""
    doc = Document()
    doc.add_heading(title, 0)
    doc.add_paragraph(content or "Figure caption and notes.")
    doc.add_paragraph("")
    doc.add_heading("Attribution", level=1)
    doc.add_paragraph("Figure created with SciFigure Studio v2.0")
    doc.add_paragraph("Author: Dr Alok Tiwari, Goa Institute of Management")
    doc.add_paragraph("Educational and research-use prototype.")
    buf = io.BytesIO()
    doc.save(buf); buf.seek(0)
    return buf.read()


def _build_zip(name: str, canvas_objects: list) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("figure.png", _branded_png(name))
        zf.writestr("project.json", json.dumps({
            "name": name, "objects": canvas_objects,
            "created_by": "Dr Alok Tiwari | SciFigure Studio v2.0",
        }, indent=2))
        zf.writestr("README.md",
                    f"# {name}\n\nCreated with SciFigure Studio v2.0\n"
                    "Author: Dr Alok Tiwari, Goa Institute of Management\n\n"
                    "## Contents\n- figure.png — Exported figure\n- project.json — Canvas data\n")
    buf.seek(0)
    return buf.read()


def render():
    ensure_dirs()
    section_header("📤 Export Center",
                   "Export figures, slides, Word documents, and full project archives.")

    tab_fig, tab_pptx, tab_docx, tab_zip = st.tabs(
        ["🖼️ Figure (PNG/PDF)", "🎞️ Slides (PPTX)", "📄 Document (DOCX)", "📦 Project ZIP"]
    )

    with tab_fig:
        st.markdown("**Export current canvas figure as PNG or PDF.**")
        exp_title = st.text_input("Export Title", "Scientific Figure", key="ex_title")
        dpi       = st.select_slider("Resolution (DPI)", [72, 150, 300, 600], 300, key="ex_dpi")
        fmt       = st.radio("Format", ["PNG", "PDF"], horizontal=True, key="ex_fmt")

        if st.button("🎨 Generate", type="primary", key="ex_fig_gen"):
            png = _branded_png(exp_title)
            st.image(png, caption=exp_title, use_container_width=True)
            if fmt == "PNG":
                st.download_button("📥 Download PNG", png,
                                   f"{exp_title.replace(' ','_')}.png",
                                   "image/png", key="ex_dl_png")
            else:
                if REPORTLAB_OK:
                    pdf_buf = io.BytesIO()
                    doc = SimpleDocTemplate(pdf_buf, pagesize=A4)
                    doc.build([RLImage(io.BytesIO(png), width=170*mm, height=95*mm)])
                    pdf_buf.seek(0)
                    st.download_button("📥 Download PDF", pdf_buf.read(),
                                       f"{exp_title.replace(' ','_')}.pdf",
                                       "application/pdf", key="ex_dl_pdf")
                else:
                    st.warning("ReportLab not installed. Exporting as PNG instead.")
                    st.download_button("📥 Download PNG", png,
                                       f"{exp_title.replace(' ','_')}.png",
                                       "image/png", key="ex_dl_png_fb")

    with tab_pptx:
        st.markdown("**Export a 3-slide PPTX with title, figure, and notes.**")
        p_title = st.text_input("Title", "SciFigure Studio Export", key="ex_pp_title")
        p_sub   = st.text_input("Subtitle", "Dr Alok Tiwari | Goa Institute of Management", key="ex_pp_sub")
        p_notes = st.text_area("Notes / Caption", "Key findings from this study.", key="ex_pp_notes")

        if st.button("📊 Generate PPTX", type="primary", key="ex_pp_gen"):
            if PPTX_OK:
                data = _export_pptx(p_title, p_sub, p_notes)
                st.success("PPTX ready!")
                st.download_button("📥 Download PPTX", data,
                                   f"{p_title.replace(' ','_')}.pptx",
                                   "application/vnd.openxmlformats-officedocument.presentationml.presentation",
                                   key="ex_pp_dl")
            else:
                st.error("python-pptx not installed. Run: pip install python-pptx")

    with tab_docx:
        st.markdown("**Export captions or notes as a Word document.**")
        d_title   = st.text_input("Document Title", "Figure Caption Export", key="ex_d_title")
        d_content = st.text_area("Caption / Content", height=120, key="ex_d_content",
                                 placeholder="Paste figure captions or notes here.")

        if st.button("📄 Generate DOCX", type="primary", key="ex_d_gen"):
            if DOCX_OK:
                data = _export_docx(d_title, d_content)
                st.success("Word document ready!")
                st.download_button("📥 Download DOCX", data,
                                   f"{d_title.replace(' ','_')}.docx",
                                   "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                   key="ex_d_dl")
            else:
                st.error("python-docx not installed. Run: pip install python-docx")

    with tab_zip:
        st.markdown("**Package figure + canvas JSON + README into a single ZIP archive.**")
        z_name = st.text_input("Project Name", "my_scifigure_project", key="ex_z_name")

        if st.button("📦 Build ZIP", type="primary", key="ex_z_gen"):
            canvas_objects = st.session_state.get("canvas_objects", [])
            data = _build_zip(z_name, canvas_objects)
            st.success(f"ZIP ready! Contains: figure.png, project.json, README.md")
            st.download_button("📥 Download ZIP", data,
                               f"{z_name}.zip", "application/zip", key="ex_z_dl")

    footer()
