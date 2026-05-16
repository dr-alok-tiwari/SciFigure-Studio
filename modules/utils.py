"""
SciFigure Studio v2 — Shared Utilities
"""
import io
import os
import json
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def ensure_dirs():
    for d in ["outputs/png", "outputs/pdf", "outputs/pptx", "outputs/docx", "outputs/json"]:
        os.makedirs(d, exist_ok=True)


def fig_to_bytes(fig, dpi=150, fmt="png") -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format=fmt, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def save_json(path: str, data: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def load_json(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def section_header(title: str, subtitle: str = ""):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.markdown(
            f'<p style="color:#4A5568;font-size:0.95rem;margin:-4px 0 18px 0;">{subtitle}</p>',
            unsafe_allow_html=True,
        )


def html_table(rows: list[dict], col_order: list[str] | None = None) -> str:
    """Render a list of dicts as an HTML table — zero pyarrow dependency."""
    if not rows:
        return ""
    cols = col_order or list(rows[0].keys())
    header = "".join(
        f"<th style='padding:7px 12px;text-align:left;color:#1E6F9F;"
        f"background:#EFF6FF;font-size:0.82rem;font-weight:700;"
        f"border-bottom:2px solid #D1E4F0;white-space:nowrap;'>{c.replace('_',' ').title()}</th>"
        for c in cols
    )
    body = ""
    for i, row in enumerate(rows):
        bg = "#FAFCFF" if i % 2 == 0 else "#FFFFFF"
        cells = "".join(
            f"<td style='padding:6px 12px;font-size:0.84rem;color:#1A2332;"
            f"border-bottom:1px solid #E9F0F6;'>{row.get(c,'')}</td>"
            for c in cols
        )
        body += f"<tr style='background:{bg};'>{cells}</tr>"
    return (
        f"<div style='overflow-x:auto;border-radius:8px;border:1px solid #D1E4F0;margin:10px 0;'>"
        f"<table style='width:100%;border-collapse:collapse;'>"
        f"<thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>"
    )
