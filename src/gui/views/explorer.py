"""Page "KG-Explorer": browse the knowledge graph around chosen entities.

The full KG (~17,000 nodes for Economic_KG.csv) cannot be drawn readably,
so this page always shows a neighbourhood: the chosen entities plus their
neighbours up to the chosen number of hops, capped at a maximum node count.
"""

import pandas as pd
import streamlit as st

from graph_view import COLOR_FOCUS, EDGE_CONTEXT, render_graph
from resources import get_backend, get_config

cfg = get_config()

st.title("KG-Explorer")

try:
    backend = get_backend(cfg)
except Exception as exc:
    st.error(f"Knowledge Graph konnte nicht geladen werden: {exc}")
    st.page_link("views/settings.py", label="Einstellungen prüfen", icon=":material/tune:")
    st.stop()

stats = backend.stats()
c = st.columns(3)
c[0].metric("Knoten", f"{stats['Knoten']:,}".replace(",", "."))
c[1].metric("Tripel", f"{stats['Tripel']:,}".replace(",", "."))
c[2].metric("Backend", backend.name)
st.caption(f"Quelle: {stats['Quelle']}")


@st.cache_data(show_spinner=False)
def _names(source):
    return backend.node_names()


names = _names(stats["Quelle"])

# Default: the entities of the last run, otherwise the best-connected node
last = st.session_state.get("last_result")
default = [e for e in (last.found_entities if last else []) if e in names][:3]
if not default and names:
    default = backend.hub_nodes(1)

col1, col2, col3 = st.columns([3, 1, 1])
centre = col1.multiselect("Entitäten (tippen zum Suchen)", names, default=default)
hops = col2.slider("Hops", 1, 3, 1)
max_nodes = col3.slider("Max. Knoten", 10, 300, 60, step=10)

if not centre:
    st.info("Wähle mindestens eine Entität.")
    st.stop()

triples = backend.neighbourhood(centre, hops=hops, max_nodes=max_nodes)
edges = [{"head": h, "rel": r, "tail": t, "color": EDGE_CONTEXT, "width": 1}
         for h, r, t in triples]
node_styles = {n: {"color": COLOR_FOCUS, "size": 24} for n in centre}

st.caption(f"{len({n for h, _, t in triples for n in (h, t)} | set(centre))} Knoten, "
           f"{len(triples)} Kanten. Knoten lassen sich verschieben, Mausrad zoomt.")
render_graph(edges, node_styles, height=cfg["viz_height"])

with st.expander("Tripel als Tabelle"):
    st.dataframe(pd.DataFrame(triples, columns=["Kopf (n)", "Relation (r)", "Ende (m)"]),
                 hide_index=True, width="stretch")
