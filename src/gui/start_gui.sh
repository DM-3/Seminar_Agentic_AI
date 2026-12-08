#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# GraphTrace GUI starten (Linux / macOS):  ./src/gui/start_gui.sh
#  1. legt beim ersten Start die virtuelle Umgebung src/venv an
#  2. installiert fehlende Pakete aus src/gui/requirements.txt
#  3. startet die GUI im Browser (http://localhost:8501)
# ---------------------------------------------------------------------------
set -e
cd "$(dirname "$0")/.."

PYTHON=${PYTHON:-python3}
if [ ! -x venv/bin/python ]; then
    echo "[Setup] Erstelle virtuelle Umgebung in src/venv ..."
    "$PYTHON" -m venv venv
fi

if ! venv/bin/python -c "import streamlit, pyvis, networkx, openai, sentence_transformers, neo4j, dotenv" >/dev/null 2>&1; then
    echo "[Setup] Installiere Pakete - beim ersten Mal dauert das einige Minuten ..."
    venv/bin/python -m pip install --upgrade pip
    venv/bin/python -m pip install -r gui/requirements.txt
fi

if [ ! -f .env ]; then
    echo "[Hinweis] src/.env fehlt. Kopiere src/.env.example nach src/.env und trage"
    echo "          deinen ACCLOUD_API_KEY ein, oder gib den Key in der GUI ein."
fi

echo "[Start] GraphTrace GUI - Beenden mit Strg+C"
exec venv/bin/python -m streamlit run gui/app.py --browser.gatherUsageStats false
