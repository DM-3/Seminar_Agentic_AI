#import "../TUBAF_typst_template/tubaf_template.typ" as tubaf
#import "slides_bjoern.typ" as bjoern


#show: tubaf.presentation.with(
  title: "Knowledge Graphen & GraphTrace",
  subtitle: [Projektseminar Informatik/Robotik\ Agentic AI WS 2026/27],
  author: "Prof. Dr.-Ing. Dr. h.c. Nick Nayme, Shorton Kreditz",
  bottom-text: [#tubaf.longdate(datetime.today())\ Wintersemester],
  lang: "de"
)

#outline(depth: 1)

= Einleitung

- Large Language Modelle (LLMs) sind sehr gut in der Verarbeitung und Ausgabe von Texten in natürlicher Sprache mit starkem kontextuellem Verständnis.
- Das Wissen des Sprachmodells selbst stammt aus den Trainingsdaten und ist innerhalb der vielen Parameter des Modells gespeichert.
- daraus ergeben sich folgende Schwächen @LLMStruggles2023:
  - Wissen ist statisch
  - Wissen spiegelt Lücken in den Trainingsdaten ()
  - Wissen ist nicht tiefgründig genug
  - -> Halluzinationen, knowledge cutoff date
- -> denkbar besser Ansatz: Fähigkeiten der Textverarbeitung mit dynamischen Quellen kombinieren

== RAG & Knowledge Graphen          // Martin
*Retrieval Augmented Generation:* Beim Generieren von Ausgaben werden Elemente aus externen Datenquellen dem Kontext beigefügt @RAG2021.
- Vorbereitung der Daten: Indizierung von Chunks / Vektordatenbanken
- Bei Anfrage: Suche nach geeigneten Quellen -> Anfügen an Prompt -> LLM generiert Antwort
- Multi-hop-Anfragen benötigen

*Knowledge Graphen:* Wissensbasis welche neben indizierbaren Entitäten auch Zusammenhänge zwischen den Entitäten abbildet.
- Vorbereitung der Daten:
  - entity extraction, relation extraction, entity alignment
  - end-to-end extraction
- GraphRAG @GraphRAG2025, Think-On-Graph @ThinkOnGraph2024, GRAG @GRAG2025, LazyGraphRAG, LEGO-GraphRAG...

== GraphTrace                       // Martin
#grid(
  columns: (1fr, 1fr),
  column-gutter: 1cm
)[
  Retrieval Framework für Multi-Hop Anfragen @GraphTrace2025
  - Entity Extraction
  - Path Finding
  - Query Decomposition
  - Path Ranking
  - Aggregation
  - Answer Generation
][
  #image("media_martin/graphtrace_pipeline.png", height: 10cm)
]

== Forschungsfragen                 // individuell
- Wie können Knoten und Beziehungen mit Quelldokumenten und Fundstellen verknüpft werden?
- Wie lässt sich nachvollziehen welche Graph-Pfade verwendet wurden?
- Wie wirken sich Veränderungen an der modularen Pipeline aus?
- Wie unterscheiden sich GraphTrace und ein konventionelles, textbasiertes RAg System bei technischen Fragen zu denselben Dokumentationen hinsichtlich Antwortkorrektheit, Belegtreue und Laufzeit?

#bjoern.forschungsfrage                // Björn

#pagebreak() // Ben Forschungsfrage
*Wie unterscheiden sich GraphTrace und ein konventionelles, textbasiertes RAg System bei technischen Fragen zu denselben Dokumentationen hinsichtlich Antwortkorrektheit, Belegtreue und Laufzeit?*
#v(0.7em)
#set par(leading: 1.1em)
- *Antwortkorrektheit:* Ist die gegebene Antwort sachlich richtig und vollständig?
- *Belegtreue:* Belegen die angegebenen Quellen die jeweilige Aussage und lassen sie sich in der Dokumentation überprüfen?
- *Laufzeit:* Wie lange dauert eine Anfrage vom Eingang der Frage bis zur fertigen Antwort?
- Für einen fairen Vergleich bleiben Dokumente, Fragen und Sprachmodell gleich.
- Die Auswertung benötigt Referenzantworten und überprüfbare Fundstellen. Die Verknüpfung von Graphknoten mit Quellen und Textstellen ist dafür eine wichtige Voraussetzung.


= Literaturrecherche                //...


== Stand des Projektes
// Ben
#grid(
  columns: (1.2fr, 0.8fr),
  column-gutter: 1cm,
  align: top,
  [
    === Docker
    #v(1em)
    - *Ziel:* GUI unter Windows und Linux starten, ohne Python oder Pakete lokal zu installieren.
    - *Image:* Enthält Python, Abhängigkeiten, GUI, Knowledge Graph und den Standard-Cross-Encoder. Das Modell im Image verkürzt den ersten Start, vergrößert aber den Download.
    - *Sicherheit:* Der API-Key wird nicht ins Image eingebaut, sondern beim Start über eine lokale `.env`-Datei übergeben.
    - *Stand:* Dockerfile und Compose-Datei sind vorbereitet. Plattformtests und Veröffentlichung als GHCR-Image stehen noch an.
  ],
  [
    #align(center)[
      #image("media_ben/mermaid-diagram-2026-12-14-001201.png", height: 12cm)
    ]
  ],
)

== GUI                              // Björn
#bjoern.gui
== Academic Cloud                   // Felix
#grid(
  columns: (1fr, 1fr),
  column-gutter: 1cm
)[
  *Gpt 4o in Graphtrace*
][
  #box(stroke: 1pt)[
    #image("media_felix/kg-llm-ir1.png", width: 10cm)
    #image("media_felix/kg-llm-ir2.png", width: 10cm)
  ]
]
#pagebreak()
#grid(
  columns: (1fr, 1fr),
  column-gutter: 1cm
)[
  *Approach 1: Strata*
][
  #box(stroke: 1pt)[
    #image("media_felix/Strata.png", width: 10cm)
    #image("media_felix/StrataAutodiscovery.png", height: 10cm)
    #image("media_felix/StrataRuntime.png",width: 10cm)
  ]
]
#pagebreak()
#grid(
  columns: (1fr, 1fr),
  column-gutter: 1cm
)[
  *Approach 2: Accedemic Cloud*
][
  #box(stroke: 1pt)[
    #image("media_felix/SaiaAPI.png", width: 10cm)
  ]
]
#pagebreak()
#grid(
  columns: (1fr, 1fr),
  column-gutter: 1cm
)[
  *Approach 1: Strata*
][
  #box(stroke: 1pt)[
    #image("media_felix/ModelComparison.png", width: 10cm)
  ]
]

== Knowledge Graphen                // Martin
#grid(
  columns: (1fr, 1fr),
  column-gutter: 1cm
)[
  *Pdf Parsing:*
  - docling
  - Beschreibung von Bildern über SmolVLM
  - Ausgabe
    - Markdown: gesamter Text als Kontext für Extraktion
    - JSON: Differenzierung einzelner Textelemente

  *KG Extraktion*
  - end-to-end Prototyp mit Deepseek V4 Flash (1M Token Context Window)
][
  #box(stroke: 1pt)[
    #image("media_martin/source_referencing.png", height: 10cm)
  ]
]

= Ausblick                          // individuell
== Probleme
== Lösungsideen

#bjoern.ausblick                       // Björn


= Diskussion & Fragen



#bibliography("../bibliography/references.bib", title: "Quellen")
