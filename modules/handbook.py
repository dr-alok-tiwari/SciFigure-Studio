"""
SciFigure Studio v2 — Scientific Figure Design Handbook
A comprehensive, self-contained reference for researchers and graduate students.
"""
import io
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header

# ── Content data ─────────────────────────────────────────────────────

CHAPTERS = [
    "1. Why Figures Matter",
    "2. Figure Types & When to Use Them",
    "3. Color — The Most Misused Element",
    "4. Typography in Scientific Figures",
    "5. Resolution, DPI, and File Formats",
    "6. Panel Layout & Figure Sizing",
    "7. Axes, Scales & Statistical Annotations",
    "8. Legends, Scale Bars & Captions",
    "9. Graphical Abstracts",
    "10. Poster Design",
    "11. Accessibility & Colorblind Safety",
    "12. Journal-Specific Requirements",
    "13. Common Mistakes & How to Avoid Them",
    "14. Submission Checklist",
]

CONTENT = {

"1. Why Figures Matter": {
"summary": "Figures are the primary vehicle through which data becomes knowledge. A single well-constructed figure can make or break a reviewer's first impression.",
"rules": [
    ("Figures drive decisions", "Reviewers assess figures before reading methods. If your figure is unclear or misleading, the paper is rejected before the text is evaluated."),
    ("One figure, one message", "Every figure should be designed to communicate a single, clear finding. If you find yourself writing a complex caption just to explain what the figure shows, the figure has too much in it."),
    ("Design for the reader, not the author", "You know what your figure means. The reader does not. Every label, color choice, and layout decision should be made with a naive reader in mind."),
],
"tips": [
    "Print your figure at actual publication size and read it from arm's length. If you cannot read the labels, neither can a reviewer.",
    "Show your figure to a colleague outside your specific subfield. If they cannot identify the key finding in 10 seconds, redesign.",
    "Figures in high-impact journals (Nature, Cell, NEJM) are almost always simple — a single bar chart, one clearly labeled panel.",
],
"do_not": [],
},

"2. Figure Types & When to Use Them": {
"summary": "Choosing the wrong figure type is one of the most common errors. The choice should follow directly from what you are trying to show, not from what looks impressive.",
"rules": [
    ("Comparing groups", "Use bar charts (means ± SD) or box plots (medians, IQR) for group comparisons. Prefer box/violin plots when N > 10 because they show distribution, not just mean."),
    ("Change over time / continuous", "Use line plots. Do not use bar charts for time series data — they imply the values between bars do not exist."),
    ("Relationship between two continuous variables", "Use scatter plots. Overlay a regression line if you have a hypothesis about the relationship."),
    ("Three or more variables", "Use scatter plots with a third variable encoded in color or size, or small multiples. Do NOT use 3D charts — they are almost never interpretable."),
    ("Proportions", "Use stacked bar charts or waffle charts. Avoid pie charts when comparing more than 3–4 categories or when differences are small (< 5%)."),
    ("Correlation matrix / heatmaps", "Use clustered heatmaps with clear color scales, centered on zero for diverging data."),
    ("Survival data", "Kaplan–Meier curves. Always include number-at-risk table beneath the curve."),
    ("Clinical uncertainty / meta-analysis", "Forest plots with point estimates, CIs, and I² heterogeneity."),
    ("Distribution", "Histogram (large N), violin plot (group comparison), or ECDF (cumulative)."),
],
"tips": [
    "When in doubt, use the simplest chart type. A well-executed bar chart beats a confusing radar chart every time.",
    "Show individual data points overlaid on bar/box plots whenever N < 30. Tools like 'beeswarm' or 'strip plots' are ideal.",
    "Never use a pie chart in a manuscript. They are difficult to read and add no information over a simple table or bar chart.",
],
"do_not": [
    "Never use 3D bar charts, 3D pie charts, or 3D scatter plots in manuscripts.",
    "Never use a pie chart with > 5 slices.",
],
},

"3. Color — The Most Misused Element": {
"summary": "Color should encode information, not decorate. Used correctly, color reduces cognitive load. Used incorrectly, it introduces ambiguity, excludes colorblind readers, and signals poor figure quality to editors.",
"rules": [
    ("Maximum 5–6 colors per figure", "Each additional color the viewer must track increases cognitive load. Use 3–4 when possible."),
    ("Color encodes one variable only", "Do not use color for decoration and data simultaneously. Pick one purpose."),
    ("Colorblind safety is mandatory", "8% of men and 0.5% of women have red-green color vision deficiency. Use colorblind-safe palettes as your default, not a special consideration."),
    ("Sequential vs Diverging vs Qualitative", "Sequential (single hue, dark → light) for ordered data. Diverging (two hues, midpoint at zero) for data with a meaningful center. Qualitative (distinct hues) for categorical data."),
    ("Contrast ratio ≥ 4.5:1 (WCAG AA)", "Text or symbols on a colored background must have sufficient contrast. Never use yellow text on white, or light gray on white."),
    ("Consistent palette within a paper", "Use the same color for the same variable across all figures. Never swap colors between figures."),
],
"tips": [
    "Safe palettes: IBM Color Design palette, ColorBrewer, Okabe-Ito (colorblind-safe 8-color set).",
    "Okabe-Ito palette: #E69F00 (orange), #56B4E9 (sky blue), #009E73 (green), #F0E442 (yellow), #0072B2 (blue), #D55E00 (vermillion), #CC79A7 (pink), #000000 (black).",
    "The viridis colormap is both perceptually uniform and colorblind-safe. Use it for heatmaps.",
    "Avoid rainbow/jet colormaps — they are perceptually non-uniform and inaccessible.",
],
"do_not": [
    "Never use red and green as the only distinguishing colors — the most common colorblind deficiency.",
    "Never use gradients or glow effects on data elements.",
    "Never use a different palette in the same paper without explicit justification.",
],
},

"4. Typography in Scientific Figures": {
"summary": "Poor typography makes figures look unprofessional and can make them unreadable in print. Size, weight, and consistency are the three rules.",
"rules": [
    ("Minimum font sizes", "Labels: ≥ 8 pt. Axis tick labels: ≥ 9 pt. Axis titles: ≥ 10 pt. Panel labels (A, B, C): ≥ 12 pt bold. Figure titles/headings (if used): ≥ 11 pt bold."),
    ("One typeface throughout a paper", "Use the same sans-serif font (Helvetica, Arial, or DejaVu Sans) across all figures. Mixing typefaces signals inconsistency."),
    ("Panel labels: A, B, C not (a), (b), (c)", "Most journals require uppercase bold panel labels in the top-left corner of each panel. Check your target journal."),
    ("No decorative fonts", "Script, handwritten, or display fonts have no place in scientific figures. Use clean sans-serif."),
    ("Avoid ALL CAPS for body text", "Uppercase text is harder to read. Reserve caps for single-letter panel labels."),
],
"tips": [
    "Check figure at 100% print size. A figure that looks fine at 1200px on screen may have 6pt text when printed at 88mm.",
    "In matplotlib, figure out the final physical size of the figure and set DPI so that fonts match journal requirements. Rule of thumb: 10pt font in a 88mm figure = fontsize 8.5 in matplotlib at 300 DPI.",
    "Align all text horizontally where possible. Rotated y-axis labels (sideways text) are harder to read than horizontal labels.",
],
"do_not": [
    "Never embed text as part of a rasterized image — keep text as vector elements so editors can resize.",
    "Never place text inside data areas without a clear background or sufficient contrast.",
],
},

"5. Resolution, DPI, and File Formats": {
"summary": "Most journal submission failures due to figures are because of resolution. DPI confusion is extremely common — here is a complete reference.",
"rules": [
    ("DPI vs PPI", "DPI (dots per inch) is for printers. PPI (pixels per inch) is for screens. For figures, what matters is that the pixel dimensions at the target physical size give ≥ 300 PPI."),
    ("Minimum 300 DPI for line art and combination figures", "Journals require 300 DPI minimum. Combination figures (photos + line art) often require 600 DPI."),
    ("Microscopy, histology, gels: ≥ 600 DPI", "Any figure with fine spatial detail must be at 600 DPI or higher."),
    ("Physical figure widths", "Single column: 80–90 mm (≈ 3.15–3.54 in). 1.5 column: 120–140 mm. Double column: 160–180 mm. Check your journal's author guide."),
    ("Calculate required pixel width", "Pixels = DPI × width_in_inches. Single column at 300 DPI: 3.15 × 300 = 945 px minimum."),
],
"format_table": [
    ("TIFF", "Lossless, large file", "Print figures, microscopy", "Required by many journals"),
    ("EPS / PDF", "Vector, scalable", "Line art, charts, diagrams", "Best for line art — infinitely scalable"),
    ("PNG", "Lossless raster", "Combination figures, web", "Acceptable for online supplements"),
    ("JPEG", "Lossy compression", "Photographs only", "Never use for figures with text or lines"),
    ("SVG", "Vector, web-native", "Interactive/web figures", "Not accepted by most print journals"),
],
"tips": [
    "In matplotlib: set figsize in inches (e.g., figsize=(3.5, 2.8) for single column) and dpi=300 in savefig. This gives you the correct physical size at 300 DPI automatically.",
    "Use fig.savefig('figure.tif', dpi=300, bbox_inches='tight') for journal submission.",
    "Check file size: a 300 DPI single-column figure should be roughly 1–5 MB as TIFF.",
],
"do_not": [
    "Never save figures as JPEG if they contain text, arrows, or line art. JPEG compression creates visible artifacts.",
    "Never upscale a low-resolution figure to meet DPI requirements — blurry upscaled images are immediately visible to reviewers.",
],
},

"6. Panel Layout & Figure Sizing": {
"summary": "Multi-panel figures require careful alignment, consistent spacing, and a clear visual hierarchy. A poorly laid out multi-panel figure signals that the data was assembled hastily.",
"rules": [
    ("Panels labeled A, B, C in reading order", "Left to right, top to bottom. Labels go in the top-left corner of each panel, bold, 12pt minimum."),
    ("Consistent panel spacing", "Use the same inter-panel gap throughout. In matplotlib, use plt.subplots_adjust or constrained_layout=True."),
    ("Align axes where comparing data", "When showing the same x-axis variable across multiple panels, align the axes and use identical scales to allow direct comparison."),
    ("No decorative borders", "Panels should not have boxes, shadows, or thick borders. Let the data speak."),
    ("White space is not wasted space", "Adequate whitespace around panels makes figures easier to read, not emptier."),
],
"tips": [
    "Plan your figure layout before building it. Sketch it on paper first — which panels need to be the same size? Which need more vertical space?",
    "In matplotlib, use gridspec for complex layouts: GridSpec(2, 3, width_ratios=[2, 1, 1]).",
    "Figures with > 6 panels should be split into supplementary figures unless the panels tell a single coherent story.",
],
"do_not": [
    "Never mix different axis scales in adjacent panels without explicit annotation.",
    "Never put 8+ panels in a single main figure — split supplementary data into supplementary figures.",
],
},

"7. Axes, Scales & Statistical Annotations": {
"summary": "The axis is the backbone of quantitative communication. Every axis decision has a direct effect on how accurately readers perceive your data.",
"rules": [
    ("Always label both axes with units", "x-axis: 'Time (days)', not 'Time'. y-axis: 'Expression (log₂ fold-change)', not 'Expression'."),
    ("Axis ranges: start where data starts", "Do not force the y-axis to start at zero unless zero is a meaningful reference point. Truncated axes can be used transparently with a break symbol."),
    ("Log scale when data spans orders of magnitude", "Use log₁₀ or log₂ scale for data spanning > 2 orders of magnitude (e.g., protein concentrations, p-values, fold-changes)."),
    ("Statistical annotations", "Exact p-values (e.g., p = 0.003), not just asterisks (*). If using asterisks, define them in the legend: *** p < 0.001; ** p < 0.01; * p < 0.05; ns = not significant."),
    ("Error bars: always specify the type", "'Error bars represent mean ± SD (n = 30)' or '± SEM (n = 30)' or '95% CI'. Never leave error bars undefined."),
    ("Gridlines: use sparingly", "Horizontal major gridlines help read values. Vertical gridlines rarely add information. Never use both horizontal and vertical gridlines — they create visual clutter."),
],
"tips": [
    "For p-values: report exact values to 2–3 significant figures (p = 0.023, not p < 0.05). Only use p < 0.001 for extremely small values.",
    "For multiple comparisons: indicate the correction method (Bonferroni, FDR, etc.) in the caption or methods.",
    "Volcano plots: label the top 5–10 most significant points by name, not all of them.",
],
"do_not": [
    "Never use both SD and SEM in the same figure without clear labeling.",
    "Never truncate y-axes on bar charts without a clear break symbol — it visually exaggerates differences.",
    "Never report p = 0.000 — use p < 0.001.",
],
},

"8. Legends, Scale Bars & Captions": {
"summary": "Legends and captions complete the figure. A figure without a clear legend or caption is incomplete and cannot be understood in isolation.",
"rules": [
    ("Legend inside the figure, not beside it", "Place legends inside the figure panel using the fewest possible entries. Outside legends waste column width."),
    ("Scale bars in spatial figures", "Any microscopy, MRI, CT, histology, or other spatial figure must have a calibrated scale bar. Label the bar with physical units (e.g., '50 μm')."),
    ("Captions are complete standalone texts", "A reader should understand the figure from the caption alone, without reading the methods or results. Include: what the figure shows, how the data was generated, n, statistical test, and what the arrows/symbols mean."),
    ("Caption structure: title sentence + explanation + statistics", "First sentence: what the figure shows. Following sentences: how the data was collected and analysed. Final sentence: statistical information."),
],
"tips": [
    "Caption format example: 'Figure 2 | Model performance across five datasets. Bar charts showing AUC (mean ± SD) for each model (n = 120 test cases per dataset). Statistical comparisons by one-way ANOVA with Tukey post-hoc test. ***p < 0.001; **p < 0.01.'",
    "Put the legend inside the figure whenever possible — it saves column width and keeps the reader's eye on the data.",
    "Never include the figure caption inside the figure image itself. Captions are submitted as separate text.",
],
"do_not": [
    "Never omit scale bars in spatial/imaging figures.",
    "Never use 'data not shown' — reviewers will ask for it. Either show the data or remove the claim.",
],
},

"9. Graphical Abstracts": {
"summary": "Graphical abstracts have become standard at most high-impact journals. They must work as standalone summaries — a reader who sees only the graphical abstract should understand the study's objective, approach, and key finding.",
"rules": [
    ("Standard dimensions", "Most journals: 1200 × 628 px at 150–300 DPI, or roughly 8.5 × 4.5 inches. Check the journal's guide — Elsevier, Nature, and Wiley all have different specs."),
    ("Five-element structure", "Objective → Dataset/Population → Method → Key Finding → Implication. Not every study fits this exactly, but most biomedical studies do."),
    ("Use icons, not photomicrographs", "Graphical abstracts are schematic. Use simple icons and clear labels, not actual data panels. The exception is when an image IS the finding (e.g., a unique specimen)."),
    ("Minimal text", "Each element should have ≤ 20 words. No methods detail. No p-values. No lengthy citations."),
    ("Readable at thumbnail size", "Graphical abstracts are often displayed at small sizes on journal landing pages. Make sure the key message is visible at 300 × 157 px."),
],
"tips": [
    "Test your graphical abstract: shrink it to 25% of full size. If you cannot read the key finding, the text is too small.",
    "Use a consistent color palette between the graphical abstract and the main figures — it reinforces the visual identity of the paper.",
    "Avoid copyright: use only your own data, open-source icons, or AI-generated illustrations. Never use icons from BioRender or similar without a valid license.",
],
"do_not": [
    "Never include a methodology flowchart as your graphical abstract — editors see thousands of these and they communicate nothing specific.",
    "Never use real clinical photos of identifiable patients without written consent.",
],
},

"10. Poster Design": {
"summary": "A conference poster is read while people are standing 1–2 metres away, usually for under 3 minutes. It must communicate the core message instantly and provide enough detail for interested readers.",
"rules": [
    ("Heading hierarchy", "Title (≥ 72pt), Section headers (≥ 36pt), Body text (≥ 24pt). Do not go below 24pt for any text that should be read at poster distance."),
    ("Less text, more figures", "A 3-column A0 poster should have 30–40% figure space, 30% text, 30% white space. More text means readers walk away."),
    ("One key finding per poster", "State the key finding in a callout box at the top. Readers who stop for 30 seconds should leave knowing one thing."),
    ("Left-to-right, top-to-bottom flow", "Readers scan in Z-pattern. Design columns to be read left to right. Number sections if the flow is not obvious."),
    ("QR code for supplementary material", "Link to preprint, dataset, or code repository. Include the short URL as text as well."),
    ("Resolution at A0 scale", "A0 is 841 × 1189 mm. At 150 DPI, that requires 4969 × 7016 px minimum. Design in vector formats (PDF, AI) and export at 150 DPI for printing."),
],
"tips": [
    "Use a simple 2- or 3-column layout. Complex multi-column layouts with varying column widths are hard to navigate.",
    "Print a test poster at A4 or A3 before going to the print shop — it reveals all typos, low-res images, and layout issues.",
    "Bring printed QR code cards (business card sized) to give to interested attendees.",
],
"do_not": [
    "Never cram a manuscript into a poster. Posters are summaries, not papers.",
    "Never use dark backgrounds with light text unless your venue has low lighting — most conference halls are bright.",
],
},

"11. Accessibility & Colorblind Safety": {
"summary": "Accessible figures are not just ethically sound — they are required by an increasing number of journals and funding agencies. Colorblind readers account for approximately 8% of the male population.",
"rules": [
    ("Never rely on color alone", "Always pair color with shape, pattern, or label as a secondary cue. A black-and-white print of your figure should remain interpretable."),
    ("Test your figures in grayscale", "Save a grayscale version of every figure and check if the key distinctions are still visible."),
    ("Use colorblind-safe palettes", "Okabe-Ito (8 colors), ColorBrewer qualitative palettes, IBM Color Design palette, or Viridis/Cividis for continuous data."),
    ("Alt text for all figures", "Write descriptive alt text for every figure for web publication. 'Bar chart showing...' is not alt text. Describe what the figure shows."),
    ("Avoid patterned fills in bar charts", "While patterns can help distinguish bars in B&W, they create visual noise in color. Prefer direct labels."),
],
"tips": [
    "Coblis (color blindness simulator) is a free tool that simulates how your figure appears to different types of colorblind readers.",
    "The most common deficiency is red-green (deuteranopia). The second most common is red-green (protanopia). Avoid using red and green as the primary distinguishing colors.",
    "Blue-orange and blue-red combinations are generally safe for the most common forms of color vision deficiency.",
],
"do_not": [
    "Never use red-green only color coding in figures — this excludes 8% of male readers.",
    "Never submit a figure without checking how it appears in grayscale.",
],
},

"12. Journal-Specific Requirements": {
"summary": "Every journal has its own figure requirements. Always check the author guide before building figures — changing figure formats at revision stage costs significant time.",
"rules": [
    ("Check before you build", "The author guide usually specifies: max figure width, required DPI, accepted file formats, panel label style, color policy (color charges?), and maximum number of figures."),
    ("Nature family", "Width: 89 mm (single) or 183 mm (double). DPI: 300 for halftones, 1000 for line art. Format: TIFF, EPS, or PDF. Panel labels: bold, 8pt. No figure titles in the image."),
    ("The Lancet", "Width: 79 mm (1 column), 164 mm (2 column). DPI: 300 (photos), 1200 (line art). Format: TIFF, EPS. Color: free for online; charge for print."),
    ("IEEE Transactions", "Width: 88.9 mm (1 column), 181.5 mm (double). DPI: 300. Format: EPS, PDF, TIFF. Fonts must be embedded."),
    ("PLOS ONE", "Width: up to 190 mm. DPI: 300. Format: TIFF, EPS, PDF. Color: free. File size limit: 10 MB per figure."),
    ("Cell / CellPress", "Width: 85 mm (1 column), 170 mm (2 column). DPI: 600 for all figures. Format: PDF (preferred), TIFF, EPS."),
],
"tips": [
    "Bookmark the journal's figure preparation guide — not the general submission instructions, but the specific figure guide.",
    "If submitting a color figure to a journal that charges for print color, ask your PI before submission.",
    "For Elsevier journals: figures must include editable text (not rasterized) in vector formats.",
],
"do_not": [
    "Never assume figure requirements are the same across journals in the same field.",
    "Never reuse a figure from a preprint in a journal submission without reformatting to the journal's specs.",
],
},

"13. Common Mistakes & How to Avoid Them": {
"summary": "These are the most frequently cited figure problems in peer review. Knowing them in advance will prevent the most common rejection reasons.",
"rules": [
    ("JPEG for line art", "JPEG compression creates visible ringing artifacts around text and sharp edges. Use PNG or TIFF for any figure with text, lines, or sharp color boundaries."),
    ("Font too small", "Figures look fine on a monitor at full screen. Check by printing at actual size, or divide your screen pixel count by your DPI setting to get the actual physical size."),
    ("Missing error bars", "A bar chart without error bars is incomplete data presentation. Even if the variation is small, it must be reported. Use SD for biological variability, SEM for estimate of the mean, 95% CI for inference."),
    ("3D charts", "3D bar charts distort perceived heights due to perspective. Reviewers and editors treat 3D charts as a signal of poor statistical training. Always use flat 2D."),
    ("Inconsistent style across figures", "Every figure in the paper should look like it belongs to the same set. Same fonts, same palette, same line weights, same panel label style."),
    ("Unlabeled axes", "Never leave axes without labels and units. 'Intensity' is not a label. 'Fluorescence Intensity (AU)' is."),
    ("Color-only information", "Never use color as the only way to distinguish between groups. Add shape, pattern, or direct labels as a backup."),
    ("Low-resolution upscaling", "A 72 DPI screenshot upscaled to 300 DPI is still 72 DPI quality. Resolution must be built in at source, not added afterwards."),
    ("Figure in wrong format", "Submitting PNG when the journal requires TIFF, or JPEG when EPS is needed. Always check before submission."),
    ("No attribution", "Methods sections should acknowledge the tools used to create figures: 'Figures were created with matplotlib v3.9 / SciFigure Studio v2.0'."),
],
"tips": [],
"do_not": [],
},

"14. Submission Checklist": {
"summary": "Run through this checklist before every journal submission. One missed item can delay publication by weeks.",
"checklist": [
    ("Resolution", "All figures ≥ 300 DPI. Microscopy/gel figures ≥ 600 DPI."),
    ("File format", "Correct format per journal guide (TIFF, EPS, PDF, or PNG as required)."),
    ("Physical size", "Figure width matches journal specifications (single/double column)."),
    ("Panel labels", "A, B, C in bold, ≥ 12pt, top-left of each panel."),
    ("Font sizes", "All text ≥ 8pt at publication size."),
    ("Axis labels", "Both axes labeled with variable name and units."),
    ("Error bars", "Present and defined in caption (SD / SEM / 95% CI, n = X)."),
    ("Statistical annotations", "Exact p-values or defined asterisk system in legend."),
    ("Legends", "All symbols and colors defined. Legend inside figure."),
    ("Scale bars", "Present in all spatial/microscopy figures with physical unit labels."),
    ("Colorblind safe", "Palette tested in grayscale and colorblind simulator."),
    ("Caption complete", "Caption includes figure number, title, methods note, n, stats."),
    ("Abbreviations defined", "All abbreviations in figure defined in caption or legend."),
    ("Fonts embedded", "PDF/EPS exports have fonts embedded (Acrobat: File → Properties → Fonts)."),
    ("No copyright", "All icons, photos, and assets are original, licensed, or open-source."),
    ("Acknowledgement", "Figure creation tool cited in Methods or Acknowledgements."),
],
},

}


def _make_colorblind_demo() -> bytes:
    """Show a red-green comparison vs. colorblind-safe palette."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 3))
    fig.patch.set_facecolor("#F4F8FB")
    cats = ["Group A", "Group B", "Group C", "Group D"]
    vals = [0.82, 0.61, 0.74, 0.88]

    # Unsafe: red-green
    axes[0].bar(cats, vals, color=["#E53E3E", "#38A169", "#E53E3E", "#38A169"])
    axes[0].set_title("❌ Red-Green Only (Inaccessible)", fontsize=10, color="#E53E3E", fontweight="bold")
    axes[0].set_ylim(0, 1.05)
    axes[0].spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Value", fontsize=9)

    # Safe: Okabe-Ito
    safe_cols = ["#0072B2", "#E69F00", "#009E73", "#CC79A7"]
    bars = axes[1].bar(cats, vals, color=safe_cols)
    axes[1].set_title("✅ Okabe-Ito Palette (Colorblind-Safe)", fontsize=10, color="#38A169", fontweight="bold")
    axes[1].set_ylim(0, 1.05)
    axes[1].spines[["top", "right"]].set_visible(False)

    plt.tight_layout(pad=1.5)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor="#F4F8FB")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def _make_dpi_demo() -> bytes:
    """Show text legibility at different font sizes."""
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.axis("off")
    fig.patch.set_facecolor("#F4F8FB")
    ax.set_facecolor("#F4F8FB")
    sizes = [(6,  "6pt — TOO SMALL (axes tick label)", "#E53E3E"),
             (8,  "8pt — Minimum for labels",           "#D69E2E"),
             (9,  "9pt — Good for axis tick labels",    "#38A169"),
             (11, "11pt — Comfortable body text",       "#1E6F9F"),
             (13, "13pt — Panel label / heading",       "#1A2332")]
    for i, (size, label, color) in enumerate(sizes):
        ax.text(0.04, 0.88 - i * 0.18, label, transform=ax.transAxes,
                fontsize=size, color=color, va="center")
    ax.set_title("Font Size Reference — Check at Publication Size", fontsize=11,
                 fontweight="bold", color="#1A2332", pad=8)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor="#F4F8FB")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def render():
    ensure_dirs()
    section_header("📖 Scientific Figure Design Handbook",
                   "A complete reference for researchers, PhD scholars, and faculty. "
                   "14 chapters covering design, color, typography, DPI, journal requirements, and accessibility.")

    st.info(
        "📌 **How to use this handbook:** Select any chapter from the dropdown. "
        "Each chapter contains design rules, practical tips, and things to avoid. "
        "The checklist in Chapter 14 can be used before every submission."
    )

    chapter = st.selectbox("Select Chapter", CHAPTERS, key="hb_chapter")
    content = CONTENT.get(chapter, {})

    if not content:
        st.warning("Chapter content not found.")
        footer()
        return

    # Summary
    st.markdown(
        f'<div class="handbook-card"><strong>Overview</strong><br>{content["summary"]}</div>',
        unsafe_allow_html=True,
    )

    # Chapter-14 special: interactive checklist
    if "checklist" in content:
        st.markdown('<div class="subsection-title">✅ Pre-Submission Checklist</div>',
                    unsafe_allow_html=True)
        st.markdown("Check off each item before submitting to any journal or conference.")
        checked = 0
        for item_label, item_desc in content["checklist"]:
            val = st.checkbox(f"**{item_label}** — {item_desc}", key=f"hb_check_{item_label}")
            if val:
                checked += 1
        total = len(content["checklist"])
        st.progress(checked / total)
        st.caption(f"{checked} / {total} items checked")
        footer()
        return

    # Format table (Chapter 5)
    if "format_table" in content:
        st.markdown('<div class="subsection-title">📋 File Format Reference</div>',
                    unsafe_allow_html=True)
        rows = [{"Format": r[0], "Compression": r[1], "Best For": r[2], "Notes": r[3]}
                for r in content["format_table"]]
        from modules.utils import html_table
        st.markdown(html_table(rows), unsafe_allow_html=True)

    # Design rules
    if content.get("rules"):
        st.markdown('<div class="subsection-title">📐 Design Rules</div>',
                    unsafe_allow_html=True)
        for rule_title, rule_body in content["rules"]:
            st.markdown(
                f'<div class="handbook-rule"><strong>{rule_title}</strong><br>'
                f'<span style="font-size:0.9rem;color:#4A5568;">{rule_body}</span></div>',
                unsafe_allow_html=True,
            )

    # Tips
    if content.get("tips"):
        st.markdown('<div class="subsection-title">💡 Practical Tips</div>',
                    unsafe_allow_html=True)
        for tip in content["tips"]:
            st.markdown(
                f'<div class="handbook-tip">💡 {tip}</div>',
                unsafe_allow_html=True,
            )

    # Do nots
    if content.get("do_not"):
        st.markdown('<div class="subsection-title">🚫 What to Avoid</div>',
                    unsafe_allow_html=True)
        for dn in content["do_not"]:
            st.markdown(
                f'<div class="handbook-warn">🚫 {dn}</div>',
                unsafe_allow_html=True,
            )

    # Embedded figures for relevant chapters
    if "Color" in chapter:
        st.markdown('<div class="subsection-title">👁️ Visual Example: Colorblind Safety</div>',
                    unsafe_allow_html=True)
        st.image(_make_colorblind_demo(), use_container_width=True)

    if "Typography" in chapter or "Resolution" in chapter:
        st.markdown('<div class="subsection-title">👁️ Visual Example: Font Size Reference</div>',
                    unsafe_allow_html=True)
        st.image(_make_dpi_demo(), use_container_width=True)

    footer()
