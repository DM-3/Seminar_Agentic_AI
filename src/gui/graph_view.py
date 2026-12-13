"""Interactive knowledge graph drawing (pyvis / vis-network) for Streamlit.

The drawing is an HTML snippet with vis-network embedded inline (works
offline) and is shown with ``st.iframe``. Nodes can be
dragged, the view zoomed and panned; hovering shows details.
"""

import html

import streamlit as st
from pyvis.network import Network

# Colours (also explained in the legend, see LEGEND)
COLOR_ENTITY = "#e8590c"      # entity extracted from the question and found in the KG
COLOR_PATH_NODE = "#1c7ed6"   # node on a selected (context) path
COLOR_OTHER_NODE = "#adb5bd"  # neighbourhood / other retrieved paths
COLOR_FOCUS = "#e8590c"       # centre node in the explorer
EDGE_SELECTED = "#1c7ed6"
EDGE_RETRIEVED = "#91a7ff"
EDGE_CONTEXT = "#ced4da"

LEGEND = (
    f"<span style='color:{COLOR_ENTITY}'>●</span> Entität aus der Frage &nbsp; "
    f"<span style='color:{COLOR_PATH_NODE}'>●</span> Knoten auf Kontextpfad &nbsp; "
    f"<span style='color:{COLOR_OTHER_NODE}'>●</span> Umgebung &nbsp; "
    f"<span style='color:{EDGE_SELECTED}'>━</span> an das LLM übergebener Pfad &nbsp; "
    f"<span style='color:{EDGE_RETRIEVED}'>━</span> gefundener, nicht ausgewählter Pfad"
)

_OPTIONS = """
{
  "physics": {
    "solver": "forceAtlas2Based",
    "forceAtlas2Based": {"gravitationalConstant": -60, "springLength": 120,
                          "avoidOverlap": 0.4},
    "stabilization": {"iterations": 250}
  },
  "edges": {"arrows": {"to": {"enabled": true, "scaleFactor": 0.6}},
            "smooth": {"type": "dynamic"},
            "font": {"size": 11, "align": "middle", "strokeWidth": 3}},
  "nodes": {"shape": "dot", "font": {"size": 14}},
  "interaction": {"hover": true, "navigationButtons": true, "keyboard": true}
}
"""


def render_graph(edges, node_styles, height=600):
    """Draw a graph in Streamlit.

    Args:
        edges: list of dicts {head, rel, tail, color, width}; duplicates
            (same head, rel, tail) keep the first (most important) style.
        node_styles: dict node -> {"color": str, "size": int, "title": str}
            nodes not listed get the neutral style.
        height: pixel height of the drawing.
    """
    net = Network(height=f"{height}px", width="100%", directed=True,
                  cdn_resources="in_line", bgcolor="#ffffff")
    net.set_options(_OPTIONS)

    nodes = list(node_styles)
    for e in edges:
        for n in (e["head"], e["tail"]):
            if n not in node_styles:
                nodes.append(n)
    for node in dict.fromkeys(nodes):
        style = node_styles.get(node, {})
        net.add_node(node, label=_short(node),
                     title=html.escape(style.get("title", node)),
                     color=style.get("color", COLOR_OTHER_NODE),
                     size=style.get("size", 10))

    drawn = set()
    for e in edges:
        key = (e["head"], e["rel"], e["tail"])
        if key in drawn:
            continue
        drawn.add(key)
        net.add_edge(e["head"], e["tail"], label=_short(e["rel"], 30),
                     title=html.escape(f"{e['head']} -[{e['rel']}]-> {e['tail']}"),
                     color=e.get("color", EDGE_CONTEXT), width=e.get("width", 1))

    page = net.generate_html(notebook=False)
    if hasattr(st, "iframe"):            # Streamlit >= 1.5x
        st.iframe(page, height=height + 20)
    else:                                # older Streamlit versions
        import streamlit.components.v1 as components
        components.html(page, height=height + 20, scrolling=False)


def _short(text, limit=40):
    text = str(text)
    return text if len(text) <= limit else text[: limit - 1] + "…"
