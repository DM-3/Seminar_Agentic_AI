"""Page "Run": ask a question, run GraphTRACE, inspect answer, paths and graph."""

import json
import traceback

import pandas as pd
import streamlit as st

from graph_view import (COLOR_ENTITY, COLOR_PATH_NODE, EDGE_CONTEXT, EDGE_RETRIEVED,
                        EDGE_SELECTED, LEGEND, render_graph)
from pipeline import path_to_text, path_to_triples, run_query
from resources import bound_widget, get_backend, get_config, get_cross_encoder, get_llm
from settings_store import available_qa_datasets

MAX_DRAWN_RETRIEVED_PATHS = 150   # keeps the drawing readable and fast

cfg = get_config()

st.title("GraphTrace – Fragen an den Knowledge Graph")


# ---------------------------------------------------------------------------
# Active configuration (short summary, details on the page "Funktionen")
# ---------------------------------------------------------------------------

def _flag(on):
    return ":green[an]" if on else ":red[aus]"


kg_label = cfg["kg_csv"].split("/")[-1] if cfg["graph_backend"] == "csv" else "Neo4j"
st.caption(
    f"**KG:** {kg_label} · **LLM:** {cfg['llm_provider']} "
    f"{cfg['llm_model'] or '(Standardmodell)'} · "
    f"**Subqueries:** {_flag(cfg['use_subqueries'])} · "
    f"**Ranking:** {_flag(cfg['use_ranking'])} (top-k {cfg['top_k']}) · "
    f"**Antwort:** {_flag(cfg['generate_answer'])}"
)
st.page_link("views/settings.py", label="Funktionen ein-/ausschalten",
             icon=":material/tune:")


# ---------------------------------------------------------------------------
# Question input
# ---------------------------------------------------------------------------

def _load_example(df, idx, dataset):
    row = df.iloc[idx]
    st.session_state["question"] = str(row["Question"])
    path_col = "Path" if "Path" in df.columns else ("path" if "path" in df.columns else None)
    st.session_state["reference"] = {
        "dataset": dataset,
        "question": str(row["Question"]),
        "answer": str(row.get("Answer", "")),
        "path": str(row[path_col]) if path_col else "",
    }


with st.expander("Beispielfrage aus einem QA-Datensatz übernehmen"):
    datasets = available_qa_datasets()
    if datasets:
        c1, c2 = st.columns([1, 3])
        dataset = c1.selectbox("Datensatz", list(datasets), key="example_dataset")
        qa_df = pd.read_csv(datasets[dataset])
        idx = c2.selectbox("Frage", range(len(qa_df)), key=f"example_idx_{dataset}",
                           format_func=lambda i: f"{i + 1}. {qa_df['Question'].iloc[i]}")
        st.button("Übernehmen", on_click=_load_example, args=(qa_df, idx, dataset))
    else:
        st.info("Keine QA-Datensätze in kg-llm-ir-local/data gefunden.")

# Streamlit forgets widget values when another page is shown; keep a copy.
if "question" not in st.session_state:
    st.session_state["question"] = st.session_state.get("_question_saved", "")
question = st.text_area("Frage", key="question", height=90,
                        placeholder="z. B. Which factor had the highest impact on "
                                    "wholesale electricity prices in advanced economies?")
st.session_state["_question_saved"] = question

ref = st.session_state.get("reference")
if ref and ref["question"] != question:
    ref = None  # the question was edited, the reference no longer applies

run_clicked = st.button("GraphTrace ausführen", type="primary",
                        disabled=not question.strip(), icon=":material/play_arrow:")


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if run_clicked:
    with st.status("GraphTrace läuft …", expanded=True) as status:
        try:
            backend = get_backend(cfg)
            client, model = get_llm(cfg)
            cross_encoder = (get_cross_encoder(cfg["cross_encoder"])
                             if cfg["use_ranking"] else None)

            def progress(step, detail=""):
                status.update(label=f"GraphTrace läuft: {step} …")
                if detail and not detail.endswith("…"):
                    status.write(f"**{step}:** {detail}")

            result = run_query(question.strip(), cfg, client, model, backend,
                               cross_encoder, progress=progress)
            st.session_state["last_result"] = result
            st.session_state["last_reference"] = ref
            status.update(label=f"Fertig in {result.timings['Gesamt']} s",
                          state="complete", expanded=False)
        except Exception as exc:  # show every error in the UI instead of crashing
            status.update(label="Fehler", state="error", expanded=True)
            st.error(f"{type(exc).__name__}: {exc}")
            with st.expander("Details (Traceback)"):
                st.code(traceback.format_exc())


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------

result = st.session_state.get("last_result")
if result is None:
    st.info("Stelle eine Frage oder übernimm eine Beispielfrage und klicke auf "
            "**GraphTrace ausführen**.")
    st.stop()

reference = st.session_state.get("last_reference")

st.divider()
st.subheader("Antwort")
st.caption(f"Frage: {result.question}")
if result.config.get("generate_answer"):
    st.markdown(result.answer or "_(keine Antwort)_")
else:
    st.info("Antwortgenerierung ist deaktiviert (nur Retrieval).")
for w in result.warnings:
    st.warning(w)

m = st.columns(5)
m[0].metric("Entitäten gefunden", f"{len(result.found_entities)}/{len(result.extracted_entities)}")
m[1].metric("Subqueries", len(result.subqueries))
m[2].metric("Pfade gefunden", len(result.all_paths))
m[3].metric("Pfade im Kontext", len(result.final_paths))
m[4].metric("Laufzeit", f"{result.timings.get('Gesamt', 0)} s")

tabs = st.tabs(["Graph", "Pfade & Ranking", "Entitäten & Subqueries",
                "Prompt & Rohdaten"] + (["Referenz"] if reference else []))

# --- Graph ------------------------------------------------------------------
with tabs[0]:
    c1, c2, c3 = st.columns(3)
    with c1:
        bound_widget(st.toggle, "Umgebung der Pfade zeigen", "viz_show_context")
    with c2:
        bound_widget(st.toggle, "Auch nicht ausgewählte Pfade zeigen", "viz_show_all_paths")
    with c3:
        bound_widget(st.slider, "Max. Knoten in der Umgebung", "viz_context_max_nodes",
                     min_value=10, max_value=200, step=10)

    edges, node_styles = [], {}
    for path in result.final_paths:
        for h, r, t in path_to_triples(path):
            edges.append({"head": h, "rel": r, "tail": t,
                          "color": EDGE_SELECTED, "width": 4})
            for n in (h, t):
                node_styles[n] = {"color": COLOR_PATH_NODE, "size": 16}
    if cfg["viz_show_all_paths"]:
        for path in result.all_paths[:MAX_DRAWN_RETRIEVED_PATHS]:
            for h, r, t in path_to_triples(path):
                edges.append({"head": h, "rel": r, "tail": t,
                              "color": EDGE_RETRIEVED, "width": 2})
        if len(result.all_paths) > MAX_DRAWN_RETRIEVED_PATHS:
            st.caption(f"Gezeichnet werden die ersten {MAX_DRAWN_RETRIEVED_PATHS} "
                       f"von {len(result.all_paths)} gefundenen Pfaden.")
    for ent in result.found_entities:
        node_styles[ent] = {"color": COLOR_ENTITY, "size": 24,
                            "title": f"{ent} (Entität aus der Frage)"}

    if cfg["viz_show_context"] or not edges:
        try:
            centre = list(node_styles) or result.found_entities
            for h, r, t in get_backend(cfg).neighbourhood(
                    centre, hops=1, max_nodes=len(centre) + cfg["viz_context_max_nodes"]):
                edges.append({"head": h, "rel": r, "tail": t,
                              "color": EDGE_CONTEXT, "width": 1})
        except Exception as exc:
            st.caption(f"Umgebung nicht verfügbar: {exc}")

    if edges or node_styles:
        st.markdown(LEGEND, unsafe_allow_html=True)
        render_graph(edges, node_styles, height=cfg["viz_height"])
    else:
        st.info("Keine Entität im Knowledge Graph gefunden, daher gibt es nichts zu zeichnen.")

# --- Paths & ranking -----------------------------------------------------------
with tabs[1]:
    if not result.ranking:
        st.info("Keine Pfade gefunden.")
    for entry in result.ranking:
        st.markdown(f"**Subquery:** {entry['subquery']}")
        st.dataframe(pd.DataFrame(
            [{"Rang": i + 1,
              "Score": None if score is None else round(score, 3),
              "Pfad": path_to_text(path)}
             for i, (score, path) in enumerate(entry["ranked"])]),
            hide_index=True, width="stretch")
    with st.expander(f"Alle {len(result.all_paths)} gefundenen Pfade"):
        st.dataframe(pd.DataFrame(
            [{"Hops": (len(p) - 1) // 2, "Pfad": path_to_text(p)}
             for p in sorted(result.all_paths, key=len)]),
            hide_index=True, width="stretch")

# --- Entities & subqueries ---------------------------------------------------
with tabs[2]:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Extrahierte Entitäten**")
        for e in result.extracted_entities:
            mark = "✅" if e in result.found_entities else "❌ nicht im KG"
            st.markdown(f"- {e} {mark}")
        if result.missing_entities:
            st.caption("Entitäten werden wie in GraphTRACE per exaktem Namensvergleich "
                       "gesucht (Groß-/Kleinschreibung zählt).")
    with c2:
        st.markdown("**Subqueries**")
        if not result.config.get("use_subqueries"):
            st.caption("Subqueries deaktiviert, die Frage selbst wird verwendet.")
        for s in result.subqueries:
            st.markdown(f"- {s}")
    st.markdown("**Laufzeiten (s)**")
    st.dataframe(pd.DataFrame([result.timings]), hide_index=True)

# --- Prompt & raw data ----------------------------------------------------------
with tabs[3]:
    st.markdown("**Prompt an das LLM für die Antwort**")
    st.code(result.answer_prompt, language="markdown")
    st.markdown("**Verwendete Konfiguration**")
    st.json(result.config)
    st.download_button("Ergebnis als JSON herunterladen",
                       json.dumps(result.to_dict(), indent=2, ensure_ascii=False),
                       file_name="graphtrace_result.json", mime="application/json")

# --- Reference (only for example questions) ---------------------------------
if reference:
    with tabs[4]:
        st.markdown(f"**Datensatz:** {reference['dataset']}")
        st.markdown(f"**Referenzantwort:** {reference['answer']}")
        if reference["path"]:
            st.markdown("**Referenzpfad (aus der QA-Erzeugung):**")
            st.code(reference["path"], language=None)
