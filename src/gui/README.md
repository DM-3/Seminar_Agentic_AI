# GraphTrace GUI

Prototyp einer Oberfläche für GraphTrace (Streamlit). Man stellt eine Frage, GraphTrace beantwortet sie über den Knowledge Graph (KG), und die GUI zeigt
- die Antwort,
- die verwendeten Graphpfade als interaktiven Graphen und als Tabelle,
- alle Zwischenschritte: Entitäten, Subqueries, Ranking, Prompt und Laufzeiten.

Auf einer zweiten Seite lassen sich einzelne Pipeline-Funktionen ein- und ausschalten.

---

## Schnellstart

| System | Start |
|---|---|
| Windows | `src\gui\start_gui.bat` doppelklicken |
| Linux / macOS | `./src/gui/start_gui.sh` |

Die GUI nutzt die **gemeinsame Projekt-Umgebung** `src/venv` und die **gemeinsame Paketliste** [`src/requirements.txt`](../requirements.txt), also dieselbe Umgebung wie im Haupt-README unter *Get Started*. Es gibt keine eigene GUI-Umgebung.

Das Skript legt `src/venv` an, falls es noch nicht existiert, und installiert die Pakete aus `src/requirements.txt`. Der erste Start dauert deshalb einige Minuten (PyTorch, docling …). Danach installiert es nur noch neu, wenn sich `src/requirements.txt` geändert hat; dafür merkt es sich die zuletzt installierte Version in `src/venv/requirements.installed`. Anschließend öffnet sich die GUI im Browser unter <http://localhost:8501>. Beenden mit `Strg+C` im Terminal.

**Voraussetzungen**
- Python 3.10 oder neuer im `PATH`
- Ein API-Key für AcademicCloud: [`src/.env.example`](../.env.example) nach `src/.env` kopieren und `ACCLOUD_API_KEY=` ausfüllen. Alternativ den Key in der GUI auf der Seite **Funktionen** eingeben; er gilt dann nur für die Sitzung.
- Neo4j ist **nicht** nötig. Der KG wird standardmäßig direkt aus der CSV-Datei geladen.
- Beim ersten Run wird der Cross-Encoder (ca. 90 MB) von Hugging Face geladen. Dafür braucht es einmalig Internet.

**Manuell starten** (im aktivierten `src/venv`, eingerichtet wie im Haupt-README):
```bash
cd src
pip install -r requirements.txt
streamlit run gui/app.py
```

Neue Pakete, egal ob für GUI, KG-Erzeugung oder QA, gehören in `src/requirements.txt`. Die Startskripte installieren sie beim nächsten Start automatisch nach.

---

## Bedienung

### Seite „Run“
1. Frage eingeben oder unter *Beispielfrage aus einem QA-Datensatz* eine Frage aus `kg-llm-ir-local/data/QA_*.csv` übernehmen.
2. **GraphTrace ausführen** klicken. Der Fortschritt der einzelnen Schritte wird live angezeigt.
3. Ergebnis-Tabs:

| Tab | Inhalt |
|---|---|
| Graph | Interaktiver Teilgraph. Orange: Entitäten der Frage. Blau: Pfade, die dem LLM als Kontext übergeben wurden. Grau: Umgebung. Knoten lassen sich verschieben, das Mausrad zoomt, Hover zeigt Details. |
| Pfade & Ranking | Top-k-Pfade je Subquery mit Cross-Encoder-Score sowie alle gefundenen Pfade |
| Entitäten & Subqueries | Welche Entitäten im KG gefunden wurden bzw. fehlen; die Subqueries; Laufzeit je Schritt |
| Prompt & Rohdaten | Exakter Prompt an das LLM, verwendete Konfiguration, Export als JSON |
| Referenz | Nur bei Beispielfragen: Referenzantwort und Referenzpfad aus dem Datensatz |

### Seite „KG-Explorer“
Zeigt die Nachbarschaft ausgewählter Entitäten (1–3 Hops). Der ganze KG mit rund 17.000 Knoten wäre als Bild nicht lesbar. Vorausgewählt sind die Entitäten des letzten Runs.

### Seite „Funktionen“
| Schalter | Wirkung, wenn **aus** |
|---|---|
| ② Subqueries erzeugen | Kein LLM-Aufruf für Subqueries; die Frage selbst wird zum Ranken der Pfade verwendet |
| ⑤ Pfad-Ranking | Kein Cross-Encoder; die kürzesten Pfade (max. *Pfade ohne Ranking*) gehen ungerankt in den Kontext |
| ⑥ Antwort generieren | Nur Retrieval, kein abschließender LLM-Aufruf (schnell, gut zum Prüfen der Pfade) |

Außerdem einstellbar:
- Parameter: top-k, Temperatur, Token-Limits, Cross-Encoder-Modell
- Sprachmodell: AcademicCloud oder lokal über Strata
- KG-Quelle: CSV-Datei oder Neo4j

**Speichern** schreibt die Einstellungen nach `src/gui/settings.json`. Die Datei ist in `.gitignore`, also lokal pro Person. API-Key und Neo4j-Passwort werden nie gespeichert.

---

## Aufbau

```
src/gui/
├── app.py               # Einstiegspunkt, Navigation zwischen den Seiten
├── views/
│   ├── run.py           # Seite "Run"
│   ├── explorer.py      # Seite "KG-Explorer"
│   └── settings.py      # Seite "Funktionen"
├── pipeline.py          # GraphTRACE für EINE Frage, mit Schaltern
├── graph_backend.py     # KG aus CSV (NetworkX) oder Neo4j, gleiche Schnittstelle
├── graph_view.py        # Graphzeichnung (pyvis / vis-network)
├── resources.py         # Session-Konfiguration, gecachte Ressourcen (KG, LLM, Cross-Encoder)
├── settings_store.py    # Standardwerte, Pfade, settings.json
├── graphtrace_import.py # importiert kg-llm-ir-local/proposed_approach/GraphTRACE.py
├── start_gui.bat / start_gui.sh
└── README.md
```

**Datenfluss eines Runs**

```
views/run.py ──► pipeline.run_query(frage, cfg, llm, backend, cross_encoder)
                   ① gt.json_chat(ENTITY_SYSTEM_PROMPT)      Entitäten       (LLM)
                   ② gt.json_chat(SUBQUERY_SYSTEM_PROMPT)    Subqueries      (LLM)   [Schalter]
                   ③ backend.check_entities                  Entitäten im KG
                   ④ backend.find_paths                      kürzeste Pfade
                   ⑤ gt.rank_paths_by_relevance              Ranking         (CE)    [Schalter]
                   ⑥ gt.chat_text(ANSWER_PROMPT_TEMPLATE)    Antwort         (LLM)   [Schalter]
             ◄── PipelineResult (alle Zwischenergebnisse + Laufzeiten)
```

### Verhältnis zum Original-GraphTrace
Die GUI **kopiert keine GraphTrace-Logik**. Sie importiert `GraphTRACE.py` (`gt`) und nutzt dessen Funktionen und Prompts. Änderungen am Original wirken also automatisch auch in der GUI. `GraphTRACE()` selbst verarbeitet ganze Datensätze und schreibt CSVs; `pipeline.run_query` wiederholt den Schleifenkörper für eine einzelne Frage. Mit allen Schaltern an entspricht das Ergebnis einer Zeile von `GraphTRACE()`.

Für die GUI wurden in `GraphTRACE.py` nur kompatible Kleinigkeiten geändert. Das Verhalten des Skripts bleibt gleich:
- Die Prompts liegen als Konstanten auf Modulebene (`ENTITY_SYSTEM_PROMPT`, `SUBQUERY_SYSTEM_PROMPT`, `ANSWER_SYSTEM_PROMPT`, `ANSWER_PROMPT_TEMPLATE`).
- `rank_paths_by_relevance(..., return_scores=False)` kann optional die Scores mitliefern.
- `build_client` verwendet einen übergebenen `api_key` (für die Eingabe in der GUI), sonst wie bisher `ACCLOUD_API_KEY`.

### CSV-Backend statt Neo4j
`graph_backend.CsvGraph` bildet die Neo4j-Abfragen aus `GraphTRACE.py` nach:
- Eine Entität gilt als gefunden bei **exakt** gleichem Knotennamen.
- Pfade sind alle **kürzesten** Pfade zwischen jedem Paar gefundener Entitäten, ohne Rücksicht auf die Kantenrichtung (wie `allShortestPaths((e1)-[*]-(e2))`). Parallele Kanten ergeben eigene Pfade.
- Ein Pfad und sein umgekehrter Pfad zählen einmal (`reverse_path` + `min`, wie im Original).

**Einziger Unterschied:** Pro Entitätspaar werden höchstens *Max. Pfade je Entitätspaar* Pfade gesammelt (Standard 200), weil Hub-Knoten sonst tausende gleich kurze Pfade erzeugen. Wer das Original-Verhalten exakt braucht, wählt auf der Seite **Funktionen** das Neo4j-Backend. Dafür muss der KG wie in [`kg-llm-ir-local/README.md`](../../kg-llm-ir-local/README.md) beschrieben importiert sein.

---

## Erweitern

### Eine neue schaltbare Funktion hinzufügen
1. **Standardwert** in [`settings_store.py`](settings_store.py) → `DEFAULTS`, z. B. `"use_source_refs": False`.
2. **Schalter** in [`views/settings.py`](views/settings.py):
   ```python
   bound_widget(st.toggle, "Quellenreferenzen anzeigen", "use_source_refs")
   ```
   `bound_widget` sorgt dafür, dass der Wert beim Seitenwechsel erhalten bleibt.
3. **Abfragen** in [`pipeline.py`](pipeline.py) → `run_query`:
   ```python
   if cfg["use_source_refs"]:
       ...
   ```
   Neue Ergebnisse als Feld in `PipelineResult` ergänzen und in [`views/run.py`](views/run.py) anzeigen, z. B. in einem neuen Tab.

### Einen anderen KG verwenden
Jede CSV mit den Spalten `n,r,m` (Kopf, Relation, Ende) funktioniert. Dateien in `kg-llm-ir-local/data/*KG*.csv` und `src/data/**/*.csv` erscheinen automatisch in der Auswahl auf der Seite **Funktionen**. Zusätzliche Spalten (z. B. Quelle oder Seite für spätere Quellenreferenzen) stören nicht.

### Ein neues Graph-Backend
Eine Klasse mit denselben Methoden wie `CsvGraph` schreiben: `check_entities`, `find_paths`, `neighbourhood`, `triples_between`, `node_names`, `hub_nodes`, `stats`, `close`. Danach in `resources.get_backend` eintragen.

---

## Bekannte Einschränkungen
- Entitäten werden per exaktem Namensvergleich gesucht, wie im Original. Weicht die LLM-Schreibweise vom Knotennamen ab, fehlt die Entität (sichtbar im Tab *Entitäten & Subqueries*).
- Ein Run dauert je nach LLM einige Sekunden bis Minuten. Es gibt drei LLM-Aufrufe, plus Wiederholungen bei ungültigem JSON.
- Quellenreferenzen (Textstellen in Dokumenten) gibt es noch nicht, weil der aktuelle KG keine liefert.
- Mehrere Browser-Tabs teilen sich die geladenen Ressourcen, haben aber getrennte Einstellungen.
