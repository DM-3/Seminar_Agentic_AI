"""GraphTrace GUI: entry point.

Start (from the folder src):
    streamlit run gui/app.py
or simply double-click / run ``gui/start_gui.bat`` (Windows) or
``gui/start_gui.sh`` (Linux/macOS), which also sets up the environment.

Pages (folder views/):
    Run          - ask a question, run GraphTRACE, see answer + graph paths
    KG-Explorer  - browse the knowledge graph around an entity
    Funktionen   - switch pipeline functions on/off, choose LLM and KG
"""

import streamlit as st

from resources import get_config

st.set_page_config(page_title="GraphTrace GUI", page_icon=":material/hub:",
                   layout="wide")

get_config()  # initialise the session configuration once

pages = [
    st.Page("views/run.py", title="Run", icon=":material/play_arrow:", default=True),
    st.Page("views/explorer.py", title="KG-Explorer", icon=":material/hub:"),
    st.Page("views/settings.py", title="Funktionen", icon=":material/tune:"),
]
st.navigation(pages).run()
