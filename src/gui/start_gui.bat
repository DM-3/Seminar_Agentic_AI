@echo off
REM ---------------------------------------------------------------------------
REM GraphTrace GUI starten (Windows). Doppelklick genuegt.
REM  1. legt beim ersten Start die virtuelle Umgebung src\venv an
REM  2. installiert fehlende Pakete aus src\gui\requirements.txt
REM  3. startet die GUI im Browser (http://localhost:8501)
REM ---------------------------------------------------------------------------
setlocal
cd /d "%~dp0.."

if not exist "venv\Scripts\python.exe" (
    echo [Setup] Erstelle virtuelle Umgebung in src\venv ...
    python -m venv venv
    if errorlevel 1 goto :no_python
)

"venv\Scripts\python.exe" -c "import streamlit, pyvis, networkx, openai, sentence_transformers, neo4j, dotenv" >nul 2>&1
if errorlevel 1 (
    echo [Setup] Installiere Pakete - beim ersten Mal dauert das einige Minuten ...
    "venv\Scripts\python.exe" -m pip install --upgrade pip
    "venv\Scripts\python.exe" -m pip install -r gui\requirements.txt
    if errorlevel 1 goto :pip_failed
)

if not exist ".env" (
    echo [Hinweis] src\.env fehlt. Kopiere src\.env.example nach src\.env und trage
    echo           deinen ACCLOUD_API_KEY ein, oder gib den Key in der GUI ein.
)

echo [Start] GraphTrace GUI - Beenden mit Strg+C
"venv\Scripts\python.exe" -m streamlit run gui\app.py --browser.gatherUsageStats false
goto :eof

:no_python
echo [Fehler] Python wurde nicht gefunden. Bitte Python 3.10+ installieren
echo          und "Add python.exe to PATH" aktivieren.
pause
exit /b 1

:pip_failed
echo [Fehler] Installation der Pakete fehlgeschlagen (siehe Meldungen oben).
pause
exit /b 1
