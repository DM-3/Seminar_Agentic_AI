"""Single place where the original GraphTRACE implementation is imported.

GraphTRACE.py lives in the cloned repository ``kg-llm-ir-local`` and is not an
installable package, so its folder is added to ``sys.path`` here. The GUI
reuses its functions (LLM client, JSON-robust LLM calls, path ranking, prompts,
Neo4j queries) instead of copying them, so changes to GraphTRACE.py are picked
up by the GUI automatically.

Usage:  ``from graphtrace_import import gt``
"""

import sys

from settings_store import GRAPHTRACE_DIR, load_env_files

load_env_files()

_GRAPHTRACE_MODULE_DIR = GRAPHTRACE_DIR / "proposed_approach"
if str(_GRAPHTRACE_MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(_GRAPHTRACE_MODULE_DIR))

import GraphTRACE as gt  # noqa: E402  (import after sys.path change)

__all__ = ["gt"]
