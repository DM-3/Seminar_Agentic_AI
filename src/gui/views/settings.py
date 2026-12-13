"""Page "Funktionen": switch pipeline functions on/off and configure LLM + KG.

Every widget is bound to a key of the configuration dict (see
settings_store.DEFAULTS). Changes apply immediately to the next run;
"Speichern" writes them to src/gui/settings.json so they survive a restart.
"""

import os

import streamlit as st

from resources import bound_widget, get_backend, get_config, get_llm
from settings_store import (DEFAULTS, SETTINGS_FILE, available_kg_csvs,
                            save_settings)

cfg = get_config()

st.title("Funktionen & Einstellungen")
st.caption("Änderungen gelten sofort für den nächsten Run. Mit **Speichern** bleiben "
           "sie auch nach einem Neustart erhalten (ohne API-Key und Passwort).")


def secret_input(label, key, help=None):
    """Password field kept in the session only (never saved to a file)."""
    st.session_state[f"w_{key}"] = st.session_state.get(key, "")
    st.text_input(label, type="password", key=f"w_{key}", help=help,
                  on_change=lambda: st.session_state.__setitem__(
                      key, st.session_state[f"w_{key}"]))


# ---------------------------------------------------------------------------
# Pipeline functions
# ---------------------------------------------------------------------------

st.header("Pipeline-Funktionen", divider="gray")
st.caption("Ablauf: Frage → ① Entitäten (LLM) → ② Subqueries (LLM) → ③ Entitäten im KG → "
           "④ kürzeste Pfade → ⑤ Ranking (Cross-Encoder) → ⑥ Antwort (LLM)")

c1, c2, c3 = st.columns(3)
with c1:
    bound_widget(st.toggle, "② Subqueries erzeugen", "use_subqueries",
                 help="Aus: keine Zerlegung, die Frage selbst wird zum Ranken der Pfade "
                      "verwendet (spart einen LLM-Aufruf).")
with c2:
    bound_widget(st.toggle, "⑤ Pfad-Ranking (Cross-Encoder)", "use_ranking",
                 help="Aus: kein Cross-Encoder, die kürzesten Pfade werden ungerankt "
                      "als Kontext übergeben (maximal 'Pfade ohne Ranking').")
with c3:
    bound_widget(st.toggle, "⑥ Antwort generieren", "generate_answer",
                 help="Aus: nur Retrieval. Zeigt Entitäten und Pfade ohne "
                      "abschließenden LLM-Aufruf.")

with st.expander("Parameter", expanded=True):
    p1, p2, p3 = st.columns(3)
    with p1:
        bound_widget(st.number_input, "top-k Pfade je Subquery", "top_k",
                     min_value=1, max_value=50, step=1,
                     disabled=not cfg["use_ranking"])
        bound_widget(st.number_input, "Pfade ohne Ranking (max.)", "max_unranked_paths",
                     min_value=1, max_value=500, step=5,
                     disabled=cfg["use_ranking"])
        bound_widget(st.number_input, "Max. Pfade je Entitätspaar (CSV)", "max_paths_per_pair",
                     min_value=1, max_value=10000, step=50,
                     help="Begrenzung der Pfadsuche im CSV-Backend. Hub-Knoten können "
                          "sonst tausende gleich kurze Pfade erzeugen.")
    with p2:
        bound_widget(st.slider, "Temperatur", "temperature",
                     min_value=0.0, max_value=1.5, step=0.1)
        bound_widget(st.number_input, "Versuche bei ungültigem JSON", "max_attempts",
                     min_value=1, max_value=10, step=1)
        bound_widget(st.text_input, "Cross-Encoder-Modell", "cross_encoder",
                     disabled=not cfg["use_ranking"])
    with p3:
        bound_widget(st.number_input, "Max. Tokens Entitäten", "entities_max_tokens",
                     min_value=50, max_value=8000, step=50)
        bound_widget(st.number_input, "Max. Tokens Subqueries", "subquery_max_tokens",
                     min_value=50, max_value=8000, step=50)
        bound_widget(st.number_input, "Max. Tokens Antwort", "answer_max_tokens",
                     min_value=50, max_value=8000, step=50)

with st.expander("Eigene Erweiterungen (Platzhalter)"):
    st.markdown(
        "Hier erscheinen künftig die Funktionen, die wir in GraphTrace ergänzen, "
        "z. B. Quellenreferenzen zu Textstellen. Eine neue Funktion wird in drei "
        "Schritten schaltbar:\n"
        "1. Standardwert in `src/gui/settings_store.py` → `DEFAULTS` eintragen\n"
        "2. Schalter hier in `src/gui/views/settings.py` mit `bound_widget(...)` ergänzen\n"
        "3. In `src/gui/pipeline.py` → `run_query` über `cfg[\"…\"]` abfragen\n\n"
        "Details: `src/gui/README.md`.")


# ---------------------------------------------------------------------------
# Language model
# ---------------------------------------------------------------------------

st.header("Sprachmodell", divider="gray")
providers = {"academiccloud": "AcademicCloud (OpenAI-kompatible API)",
             "strata": "Strata (lokal, automatische Erkennung)"}
bound_widget(st.radio, "Anbieter", "llm_provider", options=list(providers),
             format_func=providers.get, horizontal=True)

l1, l2 = st.columns(2)
with l1:
    bound_widget(st.text_input, "Basis-URL", "llm_base_url",
                 disabled=cfg["llm_provider"] == "strata")
    bound_widget(st.text_input, "Modell", "llm_model",
                 placeholder=os.getenv("LLM_MODEL", "qwen3.8-27b")
                 if cfg["llm_provider"] == "academiccloud" else "automatisch",
                 help="Leer lassen: LLM_MODEL aus .env bzw. Standardmodell "
                      "(Strata: erstes verfügbares Modell).")
with l2:
    if cfg["llm_provider"] == "academiccloud":
        has_env_key = bool(os.getenv("ACCLOUD_API_KEY"))
        secret_input("API-Key (nur für diese Sitzung)", "llm_api_key",
                     help="Wird nicht gespeichert. Dauerhaft: ACCLOUD_API_KEY in src/.env.")
        if st.session_state.get("llm_api_key"):
            st.caption(":green[API-Key aus dieser Sitzung wird verwendet.]")
        elif has_env_key:
            st.caption(":green[API-Key aus .env gefunden.]")
        else:
            st.caption(":red[Kein API-Key gefunden.] Trage ACCLOUD_API_KEY in src/.env "
                       "ein oder gib ihn oben ein.")
    else:
        st.caption("Strata muss laufen und ein Modell bereitstellen. Basis-URL und "
                   "Key werden aus ~/.strata bzw. STRATA_* in .env gelesen.")

if st.button("Verbindung zum LLM testen", icon=":material/network_check:"):
    try:
        client, model = get_llm(cfg)
        available = [m.id for m in client.models.list().data]
        ok = model in available
        (st.success if ok else st.warning)(
            f"Verbunden. Gewähltes Modell: **{model}**"
            + ("" if ok else " (nicht in der Modellliste des Servers!)"))
        with st.expander(f"{len(available)} verfügbare Modelle"):
            st.write(available)
    except Exception as exc:
        st.error(f"{type(exc).__name__}: {exc}")


# ---------------------------------------------------------------------------
# Knowledge graph
# ---------------------------------------------------------------------------

st.header("Knowledge Graph", divider="gray")
backends = {"csv": "CSV-Datei (ohne Datenbank, empfohlen)",
            "neo4j": "Neo4j-Datenbank (wie im Original)"}
bound_widget(st.radio, "Backend", "graph_backend", options=list(backends),
             format_func=backends.get, horizontal=True)

if cfg["graph_backend"] == "csv":
    options = available_kg_csvs()
    if cfg["kg_csv"] not in options:
        options.insert(0, cfg["kg_csv"])
    bound_widget(st.selectbox, "KG-Datei (Spalten n, r, m)", "kg_csv", options=options,
                 help="Gefunden in kg-llm-ir-local/data/*KG*.csv und src/data/**/*.csv.")
else:
    n1, n2, n3 = st.columns(3)
    with n1:
        bound_widget(st.text_input, "URI", "neo4j_uri")
    with n2:
        bound_widget(st.text_input, "Benutzer", "neo4j_user")
    with n3:
        secret_input("Passwort (nur für diese Sitzung)", "neo4j_password",
                     help="Leer: NEO4J_PASSWORD aus .env bzw. das Passwort aus dem "
                          "GraphTrace-README.")
    st.caption("Der KG muss in Neo4j importiert sein (siehe kg-llm-ir-local/README.md).")

if st.button("Knowledge Graph laden / testen", icon=":material/database:"):
    try:
        stats = get_backend(cfg).stats()
        st.success(f"{stats['Knoten']} Knoten, {stats['Tripel']} Tripel aus {stats['Quelle']}")
    except Exception as exc:
        st.error(f"{type(exc).__name__}: {exc}")


# ---------------------------------------------------------------------------
# Visualisation
# ---------------------------------------------------------------------------

st.header("Darstellung", divider="gray")
bound_widget(st.slider, "Höhe der Graphansicht (px)", "viz_height",
             min_value=300, max_value=1200, step=50)


# ---------------------------------------------------------------------------
# Save / reset
# ---------------------------------------------------------------------------

st.divider()


def _reset():
    cfg.clear()
    cfg.update(DEFAULTS)


b1, b2, _ = st.columns([1, 1, 3])
if b1.button("Speichern", type="primary", icon=":material/save:"):
    save_settings(cfg)
    st.toast(f"Gespeichert in {SETTINGS_FILE.name}")
b2.button("Auf Standard zurücksetzen", icon=":material/restart_alt:", on_click=_reset)
