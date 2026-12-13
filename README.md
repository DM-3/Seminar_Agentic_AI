# Seminar_Agentic_AI
Github repository for our seminar project on Agentic AI.

### directory structure
```bash
Seminar_Agentic_AI/
├── src/                    # source code and data for resulting application
│   ├── data/                   # files for raw documents, KG, QA data sets
│   ├── kg-construction/        # code for knowledge graph generation
│   ├── qa-inference/           # code for GraphTrace-based question answering
│   ├── gui/                    # graphical user interface (Streamlit), see src/gui/README.md
│   ├── requirements.txt        # required dependencies for virtual environment
│   └── .env                    # ! must create yourself; place OpenAI API key
│
├── bibliography/           # referenced literature
│   └── references.bib
│
├── report/                 # written report
│   ├── main.typ
│   ├── chapter_01.typ
│   └── chapter_xx.typ
│
├── midterm_presentation/
|
├── final_presentation/
|
├── .gitignore
├── .gitsubmodules
├── LICENSE
└── README.md
```



## Get Started
1. navigate to src directory (```cd src```)
2. create a virtual environment (```python -m venv venv```)
3. activate virtual environment (```source venv/bin/activate```)
4. install requirements (```pip install -r requirements.txt```)


## Knowledge Graph Construction
- convert source documents to structured data (docling)
```bash
source src/venv/bin/activate
cd src/data
python3 parse_pdf.py
```
- named entity recognition
- relation extraction
- (attribute extraction)


## Question Answering Inference
based on [GraphTrace](https://github.com/AnnaO8/kg-llm-ir)


## GUI
Streamlit prototype on top of GraphTrace: ask a question, see the answer, the
knowledge graph paths that were used (interactive graph) and every intermediate
step; switch pipeline functions on/off on a second page.

### How to start the GUI

1. **API key (once):** copy `src/.env.example` to `src/.env` and fill in
   `ACCLOUD_API_KEY=...` (alternatively enter the key in the GUI on the page
   *Funktionen*; it is then valid for the current session only).
2. **Start:**
   - Windows: double-click `src\gui\start_gui.bat`
   - Linux / macOS: run `./src/gui/start_gui.sh` in a terminal
3. The browser opens <http://localhost:8501> automatically. The first start
   takes a few minutes, because the script creates `src/venv` and installs
   `src/requirements.txt`; later starts take a few seconds (packages are only
   reinstalled when `src/requirements.txt` has changed).
4. **Stop:** press `Ctrl+C` in the terminal window.

The GUI uses the same environment as described in *Get Started*
(`src/venv` + `src/requirements.txt`), so with an already set up and
activated venv it can also be started manually:

```bash
cd src
streamlit run gui/app.py
```

Requirements: Python 3.10+ in `PATH`. Neo4j is **not** needed; by default
the knowledge graph is loaded from the CSV file.

Documentation (usage, architecture, how to add switchable functions):
[src/gui/README.md](src/gui/README.md)

- [x] return answer to question
- [x] visualize knowledge graph traversal
- [ ] show relevant sections in sources (needs a KG with source references)
