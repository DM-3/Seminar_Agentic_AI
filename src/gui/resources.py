"""Shared state and cached resources for all GUI pages.

- ``get_config()``: the active configuration (session-wide dict).
- ``get_backend()``, ``get_cross_encoder()``, ``get_llm()``: expensive objects,
  created once and cached by Streamlit (``st.cache_resource``) for as long
  as the relevant settings do not change.
- ``bound_widget()``: a settings widget whose value stays in the config dict,
  also when the user switches to another page and back.
"""

import os

import streamlit as st

from settings_store import load_settings, resolve_repo_path


# ---------------------------------------------------------------------------
# Configuration in the session
# ---------------------------------------------------------------------------

def get_config():
    """Configuration of this browser session (initialised from settings.json)."""
    if "config" not in st.session_state:
        st.session_state["config"] = load_settings()
    return st.session_state["config"]


def _sync_widget(key):
    st.session_state["config"][key] = st.session_state[f"w_{key}"]


def bound_widget(widget_fn, label, key, **kwargs):
    """Render ``widget_fn`` (e.g. st.toggle) bound to ``config[key]``.

    Streamlit deletes widget state of pages that are not displayed, so the
    value is stored in the config dict and written back into the widget
    before every render.
    """
    cfg = get_config()
    st.session_state[f"w_{key}"] = cfg[key]
    return widget_fn(label, key=f"w_{key}", on_change=_sync_widget,
                     args=(key,), **kwargs)


# ---------------------------------------------------------------------------
# Cached resources
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="Knowledge Graph wird geladen …", max_entries=3)
def _csv_backend(path, mtime, max_paths_per_pair):
    from graph_backend import CsvGraph
    return CsvGraph(path, max_paths_per_pair=max_paths_per_pair)


@st.cache_resource(show_spinner="Verbinde mit Neo4j …", max_entries=2)
def _neo4j_backend(uri, user, password):
    from graph_backend import Neo4jGraph
    return Neo4jGraph(uri, user, password)


def get_backend(cfg=None):
    """Graph backend chosen in the settings (raises on errors)."""
    cfg = cfg or get_config()
    if cfg["graph_backend"] == "neo4j":
        password = (st.session_state.get("neo4j_password")
                    or os.getenv("NEO4J_PASSWORD", "875421963"))
        return _neo4j_backend(cfg["neo4j_uri"], cfg["neo4j_user"], password)
    path = resolve_repo_path(cfg["kg_csv"])
    if not path.exists():
        raise FileNotFoundError(f"KG-Datei nicht gefunden: {path}")
    return _csv_backend(str(path), path.stat().st_mtime, cfg["max_paths_per_pair"])


@st.cache_resource(show_spinner="Cross-Encoder wird geladen (beim ersten Mal Download) …")
def get_cross_encoder(model_name):
    from sentence_transformers import CrossEncoder
    return CrossEncoder(model_name)


@st.cache_resource(show_spinner="Verbinde mit dem Sprachmodell …", max_entries=4)
def _llm(provider, base_url, api_key, model):
    from graphtrace_import import gt
    if provider == "strata":
        return gt.build_client(use_local=True, model=model or None)
    return gt.build_client(use_local=False, base_url=base_url,
                           api_key=api_key or None, model=model or None)


def get_llm(cfg=None):
    """(client, model) for the configured LLM provider (raises on errors)."""
    cfg = cfg or get_config()
    api_key = st.session_state.get("llm_api_key") or os.getenv("ACCLOUD_API_KEY")
    if cfg["llm_provider"] == "academiccloud" and not api_key:
        raise RuntimeError("Kein API-Key für AcademicCloud. Trage ACCLOUD_API_KEY in "
                           "src/.env ein oder gib ihn auf der Seite 'Funktionen' ein.")
    return _llm(cfg["llm_provider"], cfg["llm_base_url"], api_key, cfg["llm_model"])
