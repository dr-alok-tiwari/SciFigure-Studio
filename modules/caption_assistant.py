"""
SciFigure Studio v2 — Caption Assistant
Rule-based multi-format caption generator. No API required.
"""
import streamlit as st
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header

FIG_TYPES = [
    "Bar Chart", "Line Plot", "Scatter Plot", "Box Plot", "Violin Plot",
    "Heatmap", "Confusion Matrix", "ROC Curve", "Kaplan–Meier Curve",
    "Forest Plot", "Flowchart / Diagram", "Graphical Abstract",
    "Microscopy Image", "MRI / CT Image", "Network / Pathway Diagram",
    "Table", "Other",
]

JOURNALS = [
    "Nature / Nature Medicine", "The Lancet", "JAMA", "NEJM",
    "IEEE Transactions", "PLOS ONE", "BMJ", "Cell", "PNAS",
    "Frontiers in Medicine", "Scientific Reports", "Other",
]


def _generate_captions(data: dict) -> dict:
    fig_type = data.get("fig_type", "figure")
    purpose  = data.get("purpose", "this analysis")
    desc     = data.get("description", "")
    journal  = data.get("journal", "")
    n        = data.get("sample_size", "")
    vars_    = data.get("variables", "")
    stats    = data.get("stats", "")
    sig      = data.get("significance", "")

    n_clause    = f" (n = {n})" if n else ""
    stat_clause = f" {stats}." if stats else "."
    sig_clause  = f" {sig}" if sig else ""

    short = (
        f"**Figure.** {fig_type} showing {purpose}{n_clause}. "
        f"{desc[:80] + ('…' if len(desc) > 80 else '')}"
    )

    detailed = (
        f"**Figure.** {fig_type} illustrating {purpose}{n_clause}. "
        f"{desc}{stat_clause}{sig_clause} "
        f"{'Variables shown: ' + vars_ + '. ' if vars_ else ''}"
        f"Error bars represent mean ± SD unless otherwise noted. "
        f"Statistical comparisons were performed as indicated."
    )

    journal_style = (
        f"**Figure X | {purpose.capitalize()}.** "
        f"{fig_type} depicting {desc}{n_clause}{stat_clause} "
        f"{'Statistical significance: ' + sig + '. ' if sig else ''}"
        f"{'Abbreviations: see main text.' if journal else ''}"
    )

    ga_caption = (
        f"**Graphical Abstract.** This {fig_type.lower()} summarises {purpose}. "
        f"{desc} "
        f"The visual is designed to aid rapid comprehension for readers of {journal or 'the journal'}."
    )

    poster_caption = (
        f"**{purpose.capitalize()}** | {fig_type}\n"
        f"{desc[:120] + ('…' if len(desc) > 120 else '')}"
        f"{n_clause}"
    )

    alt_text = (
        f"{fig_type} showing {purpose}. {desc[:100]}. "
        f"{'Sample size: ' + n + '. ' if n else ''}"
        f"{'Key variables: ' + vars_ + '.' if vars_ else ''}"
    )

    methods_note = (
        f"Figures were prepared using SciFigure Studio v2.0 (Dr Alok Tiwari, "
        f"Goa Institute of Management). {fig_type} was generated from "
        f"{'the ' + desc[:50] + ' dataset' if desc else 'the study data'}."
    )

    return {
        "Short Caption": short,
        "Detailed Caption": detailed,
        "Journal-Style": journal_style,
        "Graphical Abstract Caption": ga_caption,
        "Poster Caption": poster_caption,
        "Alt Text (Accessibility)": alt_text,
        "Methods Acknowledgement": methods_note,
    }


def render():
    ensure_dirs()
    section_header("📝 Caption Assistant",
                   "Fill in your figure details to get 7 ready-to-use caption formats. No API required.")

    with st.form("cap_form"):
        st.markdown("**Figure Details**")
        c1, c2 = st.columns(2)
        with c1:
            fig_type = st.selectbox("Figure Type", FIG_TYPES, key="cap_type")
            purpose  = st.text_input("What does this figure show?",
                                     "classification accuracy across five deep learning models",
                                     key="cap_purpose")
            desc     = st.text_area("Brief Description",
                                    "ResNet-50 achieved the highest AUC of 0.977, outperforming VGG-16, EfficientNet-B4, and ViT-B/16.",
                                    height=80, key="cap_desc")
            journal  = st.selectbox("Target Journal (optional)", ["—"] + JOURNALS, key="cap_journal")
        with c2:
            n        = st.text_input("Sample Size (e.g., 120)", "", key="cap_n")
            vars_    = st.text_input("Key Variables",
                                     "AUC, accuracy, sensitivity, specificity", key="cap_vars")
            stats    = st.text_input("Statistical Test / Result",
                                     "One-way ANOVA, p < 0.001", key="cap_stats")
            sig      = st.text_input("Significance Statement",
                                     "*** p < 0.001; ** p < 0.01; * p < 0.05.", key="cap_sig")

        submitted = st.form_submit_button("📝 Generate Captions", type="primary",
                                          use_container_width=True)

    if submitted:
        data = {
            "fig_type": fig_type, "purpose": purpose, "description": desc,
            "journal": journal if journal != "—" else "",
            "sample_size": n, "variables": vars_, "stats": stats, "significance": sig,
        }
        st.session_state["cap_data"] = data

    cap_data = st.session_state.get("cap_data")
    if cap_data:
        captions = _generate_captions(cap_data)
        st.markdown('<div class="subsection-title">📋 Generated Captions</div>',
                    unsafe_allow_html=True)

        for cap_name, cap_text in captions.items():
            with st.expander(f"📄 {cap_name}", expanded=(cap_name == "Detailed Caption")):
                st.markdown(cap_text)
                st.code(cap_text.replace("**", ""), language=None)

        # Download all
        all_text = "\n\n".join(
            f"=== {name} ===\n{text.replace('**','')}"
            for name, text in captions.items()
        )
        col_a, col_b = st.columns(2)
        with col_a:
            st.download_button("📥 Download All (.txt)", all_text.encode(),
                               "captions.txt", "text/plain", key="cap_dl_txt")
        with col_b:
            # DOCX export
            try:
                from docx import Document
                from docx.shared import Pt
                doc = Document()
                doc.add_heading("Figure Captions — SciFigure Studio", 0)
                for name, text in captions.items():
                    doc.add_heading(name, level=2)
                    doc.add_paragraph(text.replace("**", ""))
                    doc.add_paragraph()
                import io
                buf = io.BytesIO()
                doc.save(buf); buf.seek(0)
                st.download_button("📥 Download All (.docx)", buf.read(),
                                   "captions.docx",
                                   "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                   key="cap_dl_docx")
            except ImportError:
                st.info("Install python-docx for .docx export.")

        # Quality checklist
        st.markdown('<div class="subsection-title">✅ Caption Quality Checklist</div>',
                    unsafe_allow_html=True)
        checks = [
            ("Figure number included (Fig. 1, Figure 2…)", bool(cap_data.get("purpose"))),
            ("Figure type clearly stated",                   bool(cap_data.get("fig_type"))),
            ("Sample size reported",                         bool(cap_data.get("sample_size"))),
            ("Statistical test / p-value included",          bool(cap_data.get("stats"))),
            ("Key variables named",                          bool(cap_data.get("variables"))),
            ("Abbreviations defined",                        False),  # user to verify
            ("Error bar type specified (SD/SEM/CI)",         False),
        ]
        for label, passed in checks:
            icon = "✅" if passed else "⬜"
            st.markdown(f"{icon} {label}")

    footer()
