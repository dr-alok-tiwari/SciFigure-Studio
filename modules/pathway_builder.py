"""
SciFigure Studio v2 — Pathway / Mechanism Builder
Node-edge diagrams for signaling cascades, ML pipelines, and clinical flows.
"""
import io
import math
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from config import PALETTE_MAIN
from modules.style_engine import footer
from modules.utils import ensure_dirs, section_header, html_table

# ── Built-in example pathways ────────────────────────────────────────
EXAMPLES = {
    "Drug Inhibits Receptor": {
        "nodes": [
            {"id": "A", "label": "Drug Molecule",    "color": "#6B46C1", "x": 1.0, "y": 4.0},
            {"id": "B", "label": "Target Receptor",  "color": "#1E6F9F", "x": 4.0, "y": 4.0},
            {"id": "C", "label": "Signal Cascade",   "color": "#E53E3E", "x": 7.0, "y": 4.0},
            {"id": "D", "label": "Cell Response",    "color": "#38A169", "x": 7.0, "y": 2.0},
        ],
        "edges": [
            {"from": "A", "to": "B", "type": "inhibition", "label": "blocks"},
            {"from": "B", "to": "C", "type": "activation", "label": "activates"},
            {"from": "C", "to": "D", "type": "activation", "label": "→"},
        ],
    },
    "ML Pipeline": {
        "nodes": [
            {"id": "A", "label": "Raw Data",          "color": "#1E6F9F", "x": 1.0, "y": 4.0},
            {"id": "B", "label": "Feature Eng.",      "color": "#2CBBB4", "x": 3.5, "y": 4.0},
            {"id": "C", "label": "ML Model",          "color": "#6B46C1", "x": 6.0, "y": 4.0},
            {"id": "D", "label": "Prediction",        "color": "#D69E2E", "x": 8.5, "y": 4.0},
            {"id": "E", "label": "Clinical Decision", "color": "#38A169", "x": 8.5, "y": 2.0},
        ],
        "edges": [
            {"from": "A", "to": "B", "type": "activation", "label": ""},
            {"from": "B", "to": "C", "type": "activation", "label": "trains"},
            {"from": "C", "to": "D", "type": "activation", "label": "outputs"},
            {"from": "D", "to": "E", "type": "activation", "label": "informs"},
            {"from": "E", "to": "C", "type": "feedback",   "label": "retrain"},
        ],
    },
    "Biomarker Signaling": {
        "nodes": [
            {"id": "A", "label": "Biomarker",        "color": "#D69E2E", "x": 1.0, "y": 4.0},
            {"id": "B", "label": "Receptor",         "color": "#1E6F9F", "x": 3.5, "y": 5.0},
            {"id": "C", "label": "Kinase Cascade",   "color": "#2CBBB4", "x": 6.0, "y": 5.0},
            {"id": "D", "label": "Gene Expression",  "color": "#8B5CF6", "x": 6.0, "y": 3.0},
            {"id": "E", "label": "Phenotype",        "color": "#38A169", "x": 9.0, "y": 4.0},
        ],
        "edges": [
            {"from": "A", "to": "B", "type": "activation", "label": "binds"},
            {"from": "B", "to": "C", "type": "activation", "label": ""},
            {"from": "B", "to": "D", "type": "activation", "label": ""},
            {"from": "C", "to": "E", "type": "activation", "label": ""},
            {"from": "D", "to": "E", "type": "activation", "label": ""},
        ],
    },
}

NODE_TYPES = {"gene": "#1E6F9F", "protein": "#2CBBB4", "drug": "#6B46C1",
              "disease": "#E53E3E", "process": "#38A169", "custom": "#D69E2E"}


def _render_pathway(nodes: list, edges: list, title: str = "Pathway Diagram") -> bytes:
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_facecolor("#F8FAFC"); fig.patch.set_facecolor("#F8FAFC")
    ax.text(6, 6.6, title, ha="center", va="center",
            fontsize=13, fontweight="bold", color="#1A2332")

    pos = {n["id"]: (n["x"], n["y"]) for n in nodes}

    # Draw edges first
    for edge in edges:
        x1, y1 = pos.get(edge["from"], (0, 3))
        x2, y2 = pos.get(edge["to"],   (0, 3))
        etype  = edge.get("type", "activation")
        lbl    = edge.get("label", "")

        if etype == "inhibition":
            ax.plot([x1, x2], [y1, y2], color="#E53E3E", lw=2, ls="--")
            mx, my = (x1+x2)/2, (y1+y2)/2
            ang = math.atan2(y2-y1, x2-x1)
            ax.plot([mx - 0.18*math.sin(ang), mx + 0.18*math.sin(ang)],
                    [my + 0.18*math.cos(ang), my - 0.18*math.cos(ang)],
                    color="#E53E3E", lw=2.5)
        elif etype == "feedback":
            ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                        arrowprops=dict(arrowstyle="->", color="#8B5CF6",
                                        lw=1.5, connectionstyle="arc3,rad=-0.42"))
        else:
            ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                        arrowprops=dict(arrowstyle="->", color="#1A2332", lw=1.5))

        if lbl:
            ax.text((x1+x2)/2, (y1+y2)/2 + 0.2, lbl,
                    fontsize=7, ha="center", va="center", color="#4A5568",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="white",
                              edgecolor="none", alpha=0.8))

    # Draw nodes on top
    for node in nodes:
        x, y  = node["x"], node["y"]
        col   = node.get("color", "#1E6F9F")
        label = node.get("label", node["id"])
        circ  = mpatches.FancyBboxPatch((x - 0.8, y - 0.45), 1.6, 0.9,
                                         boxstyle="round,pad=0.1",
                                         facecolor=col, edgecolor="white",
                                         linewidth=2, zorder=3)
        ax.add_patch(circ)
        # Wrap long labels
        if len(label) > 12:
            words = label.split()
            mid   = len(words) // 2
            label = " ".join(words[:mid]) + "\n" + " ".join(words[mid:])
        ax.text(x, y, label, ha="center", va="center", fontsize=7.5,
                color="white", fontweight="bold", zorder=4)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def render():
    ensure_dirs()
    section_header("🔗 Pathway / Mechanism Builder",
                   "Node-edge diagrams for signaling cascades, ML pipelines, and clinical decision flows.")

    tab_ex, tab_custom, tab_preview = st.tabs(["📚 Examples", "✏️ Custom Builder", "👁️ Preview & Export"])

    # ── Examples ─────────────────────────────────────────────────────
    with tab_ex:
        ex_name = st.selectbox("Select Example", list(EXAMPLES.keys()), key="pwy_ex")
        if st.button("📂 Load Example", type="primary", key="pwy_load"):
            ex = EXAMPLES[ex_name]
            st.session_state["pwy_nodes"] = list(ex["nodes"])
            st.session_state["pwy_edges"] = list(ex["edges"])
            st.session_state["pwy_title"] = ex_name
            st.success(f"Loaded: **{ex_name}**")

    # ── Custom Builder ───────────────────────────────────────────────
    with tab_custom:
        if "pwy_nodes" not in st.session_state:
            st.session_state["pwy_nodes"] = []
        if "pwy_edges" not in st.session_state:
            st.session_state["pwy_edges"] = []
        if "pwy_title" not in st.session_state:
            st.session_state["pwy_title"] = "Pathway Diagram"

        title_in = st.text_input("Diagram Title",
                                 st.session_state["pwy_title"], key="pwy_title_in")
        st.session_state["pwy_title"] = title_in

        # Add node
        st.markdown("**➕ Add Node**")
        with st.form("pwy_add_node", clear_on_submit=True):
            nc1, nc2, nc3, nc4, nc5 = st.columns(5)
            n_id    = nc1.text_input("ID (unique)", "A", key="pn_id")
            n_label = nc2.text_input("Label",       "Gene X", key="pn_label")
            n_color = nc3.color_picker("Color",     "#1E6F9F", key="pn_color")
            n_x     = nc4.number_input("X", 0.0, 11.0, 1.0, 0.5, key="pn_x")
            n_y     = nc5.number_input("Y", 0.0, 6.5, 4.0, 0.5, key="pn_y")
            if st.form_submit_button("➕ Add Node", use_container_width=True):
                existing_ids = [n["id"] for n in st.session_state["pwy_nodes"]]
                if n_id in existing_ids:
                    st.warning(f"Node '{n_id}' already exists.")
                else:
                    st.session_state["pwy_nodes"].append(
                        {"id": n_id, "label": n_label, "color": n_color, "x": n_x, "y": n_y}
                    )
                    st.success(f"Added node: {n_id} — {n_label}")

        nodes = st.session_state["pwy_nodes"]
        if nodes:
            st.markdown("**Current Nodes**")
            st.markdown(html_table(nodes, ["id", "label", "x", "y"]),
                        unsafe_allow_html=True)
            if st.button("🗑️ Clear All Nodes", key="pwy_clear_nodes"):
                st.session_state["pwy_nodes"] = []
                st.session_state["pwy_edges"] = []
                st.rerun()

        # Add edge
        st.markdown("**➕ Add Edge**")
        with st.form("pwy_add_edge", clear_on_submit=True):
            ec1, ec2, ec3, ec4 = st.columns(4)
            e_from  = ec1.text_input("From (Node ID)", "A", key="pe_from")
            e_to    = ec2.text_input("To (Node ID)",   "B", key="pe_to")
            e_type  = ec3.selectbox("Type", ["activation", "inhibition", "feedback"], key="pe_type")
            e_label = ec4.text_input("Label (optional)", "", key="pe_label")
            if st.form_submit_button("➕ Add Edge", use_container_width=True):
                node_ids = [n["id"] for n in st.session_state["pwy_nodes"]]
                if e_from not in node_ids or e_to not in node_ids:
                    st.warning("Both node IDs must exist. Add nodes first.")
                else:
                    st.session_state["pwy_edges"].append(
                        {"from": e_from, "to": e_to, "type": e_type, "label": e_label}
                    )
                    st.success(f"Added edge: {e_from} → {e_to} ({e_type})")

        edges = st.session_state["pwy_edges"]
        if edges:
            st.markdown("**Current Edges**")
            st.markdown(html_table(edges, ["from", "to", "type", "label"]),
                        unsafe_allow_html=True)
            if st.button("🗑️ Clear All Edges", key="pwy_clear_edges"):
                st.session_state["pwy_edges"] = []
                st.rerun()

    # ── Preview & Export ─────────────────────────────────────────────
    with tab_preview:
        nodes = st.session_state.get("pwy_nodes", [])
        edges = st.session_state.get("pwy_edges", [])
        title = st.session_state.get("pwy_title", "Pathway Diagram")

        if not nodes:
            st.info("No nodes yet. Use Examples or Custom Builder first.")
        else:
            img = _render_pathway(nodes, edges, title)
            st.image(img, caption=title, use_container_width=True)
            st.download_button("📥 Download PNG", img, "pathway.png",
                               "image/png", key="pwy_dl")

        st.markdown("---")
        st.markdown("**Edge Type Legend**")
        col1, col2, col3 = st.columns(3)
        col1.markdown("🟦 **Activation** — solid arrow, dark")
        col2.markdown("🟥 **Inhibition** — dashed + bar, red")
        col3.markdown("🟪 **Feedback** — curved arc, purple")

    footer()
