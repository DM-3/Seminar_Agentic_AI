"""Configuration of the GUI: default values, project paths and persistence.

All switchable pipeline functions and parameters live in one flat dict
(``DEFAULTS``). The dict is kept in ``st.session_state["config"]`` while the
app runs and can be saved to ``src/gui/settings.json`` from the settings page.

Secrets (API key, Neo4j password) are never written to settings.json. They are
read from the ``.env`` file or entered in the GUI for the current session only.

To add a new switchable function:
    1. add a default value here (and a short comment),
    2. add a widget for it in ``views/settings.py``,
    3. read it in ``pipeline.run_query`` via ``cfg["your_key"]``.
"""

import json
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

GUI_DIR = Path(__file__).resolve().parent             # src/gui
SRC_DIR = GUI_DIR.parent                              # src
REPO_ROOT = SRC_DIR.parent                            # Seminar_Agentic_AI
GRAPHTRACE_DIR = REPO_ROOT / "kg-llm-ir-local"        # cloned GraphTrace repo
GRAPHTRACE_DATA_DIR = GRAPHTRACE_DIR / "data"
SETTINGS_FILE = GUI_DIR / "settings.json"

# .env files that are read on start (first one wins for a given key)
ENV_FILES = [SRC_DIR / ".env", GRAPHTRACE_DIR / ".env", REPO_ROOT / ".env"]

# ---------------------------------------------------------------------------
# Default configuration
# ---------------------------------------------------------------------------

DEFAULTS = {
    # --- Language model -----------------------------------------------------
    "llm_provider": "academiccloud",        # "academiccloud" | "strata"
    "llm_base_url": "https://chat-ai.academiccloud.de/v1",
    "llm_model": "",                        # empty -> LLM_MODEL from .env / auto-detect

    # --- Knowledge graph ----------------------------------------------------
    "graph_backend": "csv",                 # "csv" | "neo4j"
    "kg_csv": "kg-llm-ir-local/data/Economic_KG.csv",   # relative to repo root
    "neo4j_uri": os.getenv("NEO4J_URI", "bolt://localhost:7687"),
    "neo4j_user": os.getenv("NEO4J_USER", "neo4j"),

    # --- Pipeline functions (on/off) ----------------------------------------
    "use_subqueries": True,         # LLM splits the question into subqueries
    "use_ranking": True,            # cross-encoder ranks the paths per subquery
    "generate_answer": True,        # off = retrieval only (no answer LLM call)

    # --- Pipeline parameters ------------------------------------------------
    "cross_encoder": os.getenv("CROSS_ENCODER", "cross-encoder/ms-marco-MiniLM-L-6-v2"),
    "top_k": 3,                     # paths kept per subquery after ranking
    "max_unranked_paths": 30,       # context size if ranking is switched off
    "max_paths_per_pair": 200,      # CSV backend only: cap for shortest paths per entity pair
    "temperature": 0.0,
    "max_attempts": 3,
    "entities_max_tokens": 700,
    "subquery_max_tokens": 900,
    "answer_max_tokens": 1000,

    # --- Visualisation ------------------------------------------------------
    "viz_show_all_paths": False,    # also draw retrieved but not selected paths
    "viz_show_context": True,       # draw 1-hop neighbourhood of the answer paths
    "viz_context_max_nodes": 40,
    "viz_height": 600,
}

# Values that may never end up in settings.json
SECRET_KEYS = {"llm_api_key", "neo4j_password"}


def load_settings():
    """Return DEFAULTS updated with the values stored in settings.json."""
    cfg = dict(DEFAULTS)
    if SETTINGS_FILE.exists():
        try:
            stored = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            cfg.update({k: v for k, v in stored.items()
                        if k in DEFAULTS and k not in SECRET_KEYS})
        except (OSError, json.JSONDecodeError):
            pass  # a broken settings file falls back to the defaults
    return cfg


def save_settings(cfg):
    """Write all non-secret values of cfg to settings.json."""
    data = {k: cfg[k] for k in DEFAULTS if k in cfg and k not in SECRET_KEYS}
    SETTINGS_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                             encoding="utf-8")


def load_env_files():
    """Load KEY=VALUE pairs from the known .env files (without overriding)."""
    try:
        from dotenv import load_dotenv
    except ModuleNotFoundError:
        load_dotenv = None
    for env_file in ENV_FILES:
        if not env_file.exists():
            continue
        if load_dotenv:
            load_dotenv(env_file, override=False)
        else:
            for line in env_file.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def resolve_repo_path(path):
    """Turn a path relative to the repo root into an absolute Path."""
    p = Path(path)
    return p if p.is_absolute() else REPO_ROOT / p


def available_kg_csvs():
    """KG files (columns n, r, m) that can be selected in the settings page."""
    candidates = sorted(GRAPHTRACE_DATA_DIR.glob("*KG*.csv"))
    candidates += sorted((SRC_DIR / "data").glob("**/*.csv"))
    result = []
    for path in candidates:
        try:
            header = path.open(encoding="utf-8").readline().strip().lower()
        except OSError:
            continue
        if header.replace(" ", "").startswith("n,r,m"):
            result.append(path.relative_to(REPO_ROOT).as_posix())
    return result


def available_qa_datasets():
    """Name -> path of the QA data sets that provide example questions."""
    return {p.stem.replace("QA_", ""): p
            for p in sorted(GRAPHTRACE_DATA_DIR.glob("QA_*.csv"))}
