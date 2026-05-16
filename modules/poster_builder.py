"""
SciFigure Studio v2 — Poster Builder
Generates A0/A1 conference posters as PDF via ReportLab.
"""
import io
import streamlit as st
from config import POSTER_THEMES
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header

try:
    from reportlab.lib.pagesizes import A0, A1, landscape
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                     Table, TableStyle, HRFlowable)
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
    from reportlab.lib.colors import HexColor
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

POSTER_SIZES = {
    "A0 Portrait  (841×1189 mm)": (A0, False),
    "A0 Landscape (1189×841 mm)": (A0, True),
    "A1 Portrait  (594×841 mm)":  (A1, False),
    "A1 Landscape (841×594 mm)":  (A1, True),
}


def _build_poster_pdf(data: dict, theme: dict, size_key: str) -> bytes:
    if not REPORTLAB_OK:
        return b""
    buf = io.BytesIO()
    base_size, is_landscape = POSTER_SIZES.get(size_key, (A1, False))
    page_size = landscape(base_size) if is_landscape else base_size

    doc = SimpleDocTemplate(buf, pagesize=page_size,
                            leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=16*mm)

    hdr_col = HexColor(theme["header"])
    acc_col = HexColor(theme["accent"])
    txt_col = HexColor(theme["text"])

    styles = getSampleStyleSheet()

    def _style(name, **kwargs):
        return ParagraphStyle(name, parent=styles["Normal"], **kwargs)

    title_s   = _style("T", fontSize=30, textColor=colors.white,
                        alignment=TA_CENTER, spaceAfter=4, fontName="Helvetica-Bold")
    author_s  = _style("A", fontSize=14, textColor=colors.white,
                        alignment=TA_CENTER, spaceAfter=2)
    affil_s   = _style("Af", fontSize=11, textColor=colors.white,
                        alignment=TA_CENTER, fontName="Helvetica-Oblique", spaceAfter=6)
    section_s = _style("S", fontSize=14, textColor=hdr_col,
                        fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=6)
    body_s    = _style("B", fontSize=10, textColor=txt_col,
                        alignment=TA_JUSTIFY, leading=14, spaceAfter=4)

    story = []

    # Header
    hdr_data = [
        [Paragraph(data.get("title", "Research Poster"), title_s)],
        [Paragraph(data.get("authors", "Author Names"), author_s)],
        [Paragraph(data.get("affiliation", "Institution, Department"), affil_s)],
    ]
    hdr_tbl = Table(hdr_data, colWidths=[doc.width])
    hdr_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), hdr_col),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
        ("LEFTPADDING",   (0,0), (-1,-1), 16),
        ("RIGHTPADDING",  (0,0), (-1,-1), 16),
    ]))
    story.extend([hdr_tbl, Spacer(1, 6*mm)])

    # Two-column body
    col_w = (doc.width - 10*mm) / 2

    def _section(title, text, style):
        return [Paragraph(title, section_s),
                HRFlowable(width="100%", thickness=1, color=acc_col, spaceAfter=4),
                Paragraph(text, style)]

    left_items  = _section("Background", data.get("background", "Provide background context here."), body_s)
    left_items += _section("Objectives",  data.get("objectives",  "State study objectives."), body_s)
    left_items += _section("Methods",     data.get("methods",     "Describe methodology."), body_s)

    right_items  = _section("Results",      data.get("results",      "Present key results."), body_s)
    right_items += _section("Discussion",   data.get("discussion",   "Interpret findings."), body_s)
    right_items += _section("Conclusions",  data.get("conclusions",  "State conclusions and implications."), body_s)
    right_items += _section("References",   data.get("references",   "1. Author et al. (2024) Journal Name."), body_s)

    body_tbl = Table([[left_items, right_items]],
                     colWidths=[col_w, col_w],
                     hAlign="LEFT")
    body_tbl.setStyle(TableStyle([
        ("VALIGN",       (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING",  (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(body_tbl)

    # Footer
    story.append(Spacer(1, 4*mm))
    contact = data.get("contact", "contact@institution.edu")
    story.append(Paragraph(
        f"<b>Contact:</b> {contact} &nbsp;|&nbsp; "
        f"<b>Conference:</b> {data.get('conference','Conference Name, Year')}",
        _style("Ft", fontSize=9, textColor=txt_col, alignment=TA_CENTER)
    ))

    doc.build(story)
    buf.seek(0)
    return buf.read()


def render():
    ensure_dirs()
    section_header("📌 Poster Builder",
                   "Create A0/A1 conference posters with a professional 2-column layout. Export as PDF.")

    if not REPORTLAB_OK:
        st.error("ReportLab is required. Run: `pip install reportlab`")
        footer()
        return

    tab_content, tab_style, tab_export = st.tabs(["📝 Content", "🎨 Style", "📤 Export"])

    with tab_content:
        st.markdown("**Paper Details**")
        c1, c2 = st.columns(2)
        with c1:
            title   = st.text_input("Poster Title",     "AI-Based COVID-19 Screening from Chest X-Rays", key="po_title")
            authors = st.text_input("Authors",           "Dr A. Tiwari, Prof B. Sharma", key="po_authors")
            affil   = st.text_input("Affiliation",       "Goa Institute of Management, Goa, India", key="po_affil")
            contact = st.text_input("Contact Email",     "alok.tiwari@gim.ac.in", key="po_contact")
            confr   = st.text_input("Conference & Year", "MICCAI 2025, Marrakesh, Morocco", key="po_conf")
        with c2:
            bg      = st.text_area("Background",    "Deep learning-based approaches have shown promise for automated disease screening.", height=70, key="po_bg")
            obj     = st.text_area("Objectives",    "To develop and validate a ResNet-50 model for COVID-19 detection in chest X-rays.", height=70, key="po_obj")
            methods = st.text_area("Methods",       "ResNet-50 pre-trained on ImageNet, fine-tuned on 3,886 chest X-rays. 5-fold cross-validation.", height=70, key="po_meth")
            results = st.text_area("Results",       "AUC = 0.977, Accuracy = 94.3%, Sensitivity = 93.1%, Specificity = 95.2%.", height=70, key="po_res")
            discuss = st.text_area("Discussion",    "The model performs comparably to radiologist-level screening, with strong generalizability.", height=60, key="po_disc")
            concl   = st.text_area("Conclusions",   "ResNet-50 transfer learning enables accurate, rapid COVID-19 triage in resource-limited settings.", height=60, key="po_concl")
            refs    = st.text_area("References (1 per line)", "He K et al. (2016) Deep Residual Learning. CVPR.\nWang X et al. (2017) ChestX-ray8. CVPR.", height=60, key="po_refs")

    with tab_style:
        col_t, col_s = st.columns(2)
        with col_t:
            theme_name = st.selectbox("Poster Theme", list(POSTER_THEMES.keys()), key="po_theme")
        with col_s:
            size_key = st.selectbox("Poster Size", list(POSTER_SIZES.keys()), key="po_size")
        theme = POSTER_THEMES[theme_name]

        st.markdown("**Theme Preview**")
        st.markdown(
            f'<div style="background:{theme["bg"]};border-radius:8px;padding:16px;'
            f'border:1px solid #D1E4F0;">'
            f'<div style="background:{theme["header"]};color:white;padding:10px;'
            f'border-radius:6px;text-align:center;font-weight:bold;margin-bottom:8px;">'
            f'Header — {theme_name}</div>'
            f'<div style="color:{theme["text"]};font-size:0.88rem;">Body text color preview. '
            f'Accent color: <span style="color:{theme["accent"]};font-weight:bold;">{theme["accent"]}</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with tab_export:
        if st.button("📄 Generate Poster PDF", type="primary", key="po_gen"):
            data = {
                "title": title, "authors": authors, "affiliation": affil,
                "contact": contact, "conference": confr,
                "background": bg, "objectives": obj, "methods": methods,
                "results": results, "discussion": discuss,
                "conclusions": concl, "references": refs,
            }
            theme = POSTER_THEMES[st.session_state.get("po_theme", "Blue Scientific")]
            size_key = st.session_state.get("po_size", "A1 Portrait  (594×841 mm)")
            pdf_bytes = _build_poster_pdf(data, theme, size_key)
            if pdf_bytes:
                st.success("✅ Poster PDF generated!")
                st.download_button("📥 Download PDF", pdf_bytes,
                                   "research_poster.pdf", "application/pdf",
                                   key="po_dl")
            else:
                st.error("PDF generation failed. Ensure ReportLab is installed.")

        st.markdown("---")
        st.markdown("**Poster Design Quick Tips**")
        tips = [
            "Minimum text size: **24pt body, 36pt section headers, 72pt title** at A0 scale.",
            "Keep body text to **30–40%** of poster area. White space is not wasted space.",
            "Include a **QR code** linking to your preprint or data repository.",
            "Test-print at A4/A3 before the conference to catch low-resolution images.",
            "State the **key finding** in a callout box at the top — attendees read for 30 seconds.",
        ]
        for tip in tips:
            st.markdown(f"💡 {tip}")

    footer()
