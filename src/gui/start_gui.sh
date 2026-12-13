#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# GraphTrace GUI starten (Linux / macOS):  ./src/gui/start_gui.sh
#  1. legt beim ersten Start die gemeinsame Projekt-Umgebung src/venv an
#  2. installiert die Pakete aus src/requirements.txt - beim ersten Start und
#     immer dann, wenn sich requirements.txt seit der letzten Installation
#     geaendert hat (Kopie in src/venv/requirements.installed)
#  3. startet die GUI im Browser (http://localhost:8501)
# ---------------------------------------------------------------------------
set -e
cd "$(dirname "$0")/.."

PYTHON=${PYTHON:-python3}
if [ ! -x venv/bin/python ]; then
    echo "[Setup] Erstelle virtuelle Umgebung in src/venv ..."
    "$PYTHON" -m venv venv
fi

if ! cmp -s requirements.txt venv/requirements.installed; then
    echo "[Setup] Installiere Pakete aus src/requirements.txt - beim ersten Mal dauert das einige Minuten ..."
    venv/bin/python -m pip install --upgrade pip
    venv/bin/python -m pip install -r requirements.txt
    cp requirements.txt venv/requirements.installed
fi

if [ ! -f .env ]; then
    echo "[Hinweis] src/.env fehlt. Kopiere src/.env.example nach src/.env und trage"
    echo "          deinen ACCLOUD_API_KEY ein, oder gib den Key in der GUI ein."
fi

echo "[Start] GraphTrace GUI - Beenden mit Strg+C"
exec venv/bin/python -m streamlit run gui/app.py --browser.gatherUsageStats false
