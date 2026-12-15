#import "../TUBAF_typst_template/tubaf_template.typ" as tubaf

#let _blau = tubaf.colors.Dunkelblau
#let _uniblau = tubaf.colors.Uniblau

// kleiner Kasten für die Pipeline-Grafik
#let _step(body, hl: false) = box(
  fill: if hl { _uniblau.lighten(80%) } else { luma(242) },
  stroke: if hl { 1pt + _uniblau } else { 0.6pt + luma(170) },
  inset: (x: 7pt, y: 6pt),
  radius: 3pt,
  text(size: 11pt, body),
)
#let _arrow = text(size: 13pt, fill: luma(120))[→]

#let white_box(body) = tubaf._create-box(
  [], [#v(-3mm) #body],
  color.white,
  color.black,
  tubaf.colors.Uniblau,
)

#let blue_box(body) = tubaf._create-box(
  [], body,
  colors.Uniblau.lighten(80%),
  colors.Dunkelblau,
  colors.Uniblau,
)

#let red_box(body) = tubaf._create-box(
  [], body,
  rgb("#f8d7da").lighten(20%),
  rgb("#721c24"),
  rgb("#dc3545")
)

#let green_box(body) = tubaf._create-box(
  [], body,
  rgb("#d4edda").lighten(20%),
  rgb("#155724"),
  rgb("#28a745"),
)


#show: tubaf.presentation.with(
  title: "Knowledge Graphen & GraphTrace",
  subtitle: [Projektseminar Informatik/Robotik\ Agentic AI WS 2026/27],
  author: "B. Muchow, F. Görg, B. Weckend, M. Werner",
  bottom-text: [#tubaf.longdate(datetime(day: 16, month: 12, year: 2026), lang: "de")\
                Wintersemester],
  lang: "de"
)

#outline(depth: 1)

#show heading.where(level: 1): it => {
  pagebreak(weak: true)
  align(horizon + center, text(size: 30pt, fill: tubaf.colors.Dunkelblau, it.body))
  pagebreak()
}

#show figure.where(kind: image): set figure(supplement: "Abb.")
#show figure.caption: it => text(size: 11pt)[
  #it.supplement
  #context it.counter.display(it.numbering)#it.separator
  #it.body
]





// ---------------------------------------------------------------------------
// Einleitung
// ---------------------------------------------------------------------------

= Einleitung

== Large Language Modelle   // 1
#white_box[
- Large Language Modelle (LLMs) sind sehr gut in der Verarbeitung und Ausgabe von Texten  in natürlicher Sprache mit starkem kontextuellem Verständnis @LLMSurvey2026.
- Das Wissen des Sprachmodells selbst stammt aus den Trainingsdaten und ist innerhalb der vielen Parameter des Modells gespeichert.
]

== Large Language Modelle   // 2
#white_box[
- Large Language Modelle (LLMs) sind sehr gut in der Verarbeitung und Ausgabe von Texten  in natürlicher Sprache mit starkem kontextuellem Verständnis @LLMSurvey2026.
- Das Wissen des Sprachmodells selbst stammt aus den Trainingsdaten und ist innerhalb der vielen Parameter des Modells gespeichert.
]
#grid(columns: (2fr, 1.5fr))[
  #red_box[
    Daraus ergeben sich folgende Schwächen @LLMStruggles2023:

    - Wissen ist statisch
    - Wissen spiegelt Lücken in den Trainingsdaten
    - Wissen ist nicht tiefgründig genug
    #sym.arrow Falschaussagen, Halluzinationen, ...
  ]
]

== Large Language Modelle   // 3
#white_box[
- Large Language Modelle (LLMs) sind sehr gut in der Verarbeitung und Ausgabe von Texten  in natürlicher Sprache mit starkem kontextuellem Verständnis @LLMSurvey2026.
- Das Wissen des Sprachmodells selbst stammt aus den Trainingsdaten und ist innerhalb der vielen Parameter des Modells gespeichert.
]
#grid(columns: (2fr, 1.5fr))[
  #red_box[
    Daraus ergeben sich folgende Schwächen @LLMStruggles2023:

    - Wissen ist statisch
    - Wissen spiegelt Lücken in den Trainingsdaten
    - Wissen ist nicht tiefgründig genug
    #sym.arrow Falschaussagen, Halluzinationen, ...
  ]
][
  #green_box[
    denkbare Verbesserung: 
    
    Fähigkeiten der Textverarbeitung mit dynamischen Quellen kombinieren #h(1fr)
  ]
]


== RAG & Knowledge Graphen    // 1
#white_box[
  *Retrieval Augmented Generation:* Beim Generieren von Ausgaben werden Elemente aus externen Datenquellen dem Kontext beigefügt @RAG2021. 

  - Vorbereitung der Daten: Indizierung von Chunks / Vektordatenbanken
  - Bei Anfrage: Suche nach geeigneten Quellen #sym.arrow Anfügen an Prompt #sym.arrow LLM generiert Antwort
  - Multi-hop-Anfragen erfordern das Verknüpfen von mehreren Informationsquellen
]


== RAG & Knowledge Graphen    // 2
#white_box[
  *Retrieval Augmented Generation:* Beim Generieren von Ausgaben werden Elemente aus externen Datenquellen dem Kontext beigefügt @RAG2021. 

  - Vorbereitung der Daten: Indizierung von Chunks / Vektordatenbanken
  - Bei Anfrage: Suche nach geeigneten Quellen #sym.arrow Anfügen an Prompt #sym.arrow LLM generiert Antwort
  - Multi-hop-Anfragen erfordern das Verknüpfen von mehreren Informationsquellen
]

#white_box[
  *Knowledge Graphen:* Wissensbasis welche neben indizierbaren Entitäten auch Zusammenhänge zwischen den Entitäten abbildet.

  - entity extraction, relation extraction, entity alignment
  - end-to-end extraction
  - GraphRAG @GraphRAG2025, Think-On-Graph @ThinkOnGraph2024, GRAG @GRAG2025, LazyGraphRAG, LEGO-GraphRAG...
]


== GraphTrace     // 1

#white_box[#box(width: 12.9cm)[
  _"[A] novel retrieval framework that integrates a domain-specific knowledge graph (KG) with a large language model (LLM) to improve information retrieval for complex, multi-hop queries."_ @GraphTrace2025
]]


== GraphTrace     // 2

#white_box[#box(width: 12.9cm)[
  _"[A] novel retrieval framework that integrates a domain-specific knowledge graph (KG) with a large language model (LLM) to improve information retrieval for complex, multi-hop queries."_ @GraphTrace2025
]]

#white_box[#box(width: 12.9cm)[
  Benchmark
  - Knowledge Graph aus EcoRAG Datensatz
  - Vergleich mit RAG- und GraphRAG-Ansätzen
]]


== GraphTrace     // 3

#white_box[#box(width: 12.9cm)[
  _"[A] novel retrieval framework that integrates a domain-specific knowledge graph (KG) with a large language model (LLM) to improve information retrieval for complex, multi-hop queries."_ @GraphTrace2025
]]

#white_box[#box(width: 12.9cm)[
  Benchmark
  - Knowledge Graph aus EcoRAG Datensatz
  - Vergleich mit RAG- und GraphRAG-Ansätzen
]]

#white_box[#box(width: 12.9cm)[
  Modulare Architektur
]]

#place(top + right, dy: -7mm, dx: 5mm, 
  figure(
    image("media_martin/graphtrace_pipeline.png", height: 12cm),
    caption: [Architektur der GraphTrace Pipeline, aus @GraphTrace2025]
  ))

== GraphTrace -- Entity Extraction
#grid(columns: (7cm, 1fr))[
  #white_box[
    Identifikation wichtiger Entitäten als Ausgangsknoten im Knowledge Graphen
  ]
  #white_box[
    gpt-4o-mini
  ]
][
  #figure(
    image("media_martin/entity_extraction.png", height: 10cm),
    caption: [Entity Extraction Komponente, aus @GraphTrace2025]
  )
]

== GraphTrace -- Path Finding
#grid(columns: (7cm, 1fr))[
  #white_box[
    Suche nach Pfaden im Knowledge Graphen entlang der Beziehungen zwischen Entitäten
  ]
  #white_box[
    #raw("allShortestPaths()")
  ]
][
  #figure(
    image("media_martin/path_finding.png", height: 10cm),
    caption: [Path Finding Komponente, aus @GraphTrace2025]
  )
]

== GraphTrace -- Query Decomposition
#grid(columns: (7cm, 1fr))[
  #white_box[
    Zerlegung der Anfrage in kleinere Teilanfragen
  ]
  #white_box[
    Reduktion der Komplexität
  ]
  #white_box[
    Präzisierung der Anfrage
  ]
  #white_box[
    all-MiniLM-L6-v2
  ]
][
  #figure(
    image("media_martin/query_decomposition.png", height: 10cm),
    caption: [Query Decomposition Komponente, aus @GraphTrace2025]
  )
]

== GraphTrace -- Path Ranking
#grid(columns: (7cm, 1fr))[
  #white_box[
    Zuordnung von Pfaden auf Teilanfragen basierend auf semantischer Relevanz
  ]
  #white_box[
    Score und Ranking für (subquery,path) -Paare
  ]
  #white_box[
    ms-marco-MiniLM-L-6-v2 CrossEncoder
  ]
][
  #figure(
    image("media_martin/path_ranking.png", height: 8cm),
    caption: [Path Ranking Komponente, aus @GraphTrace2025]
  )
]

== GraphTrace -- Aggregation & Answer Generation
#grid(columns: (11.5cm, 1fr))[
  #white_box[
    Auswahl der drei relevantesten Pfade für jede Teilanfrage und Zusammenfassung als Kontext
  ]
  #white_box[
    Generierung der finalen Antwort durch ein weiteres LLM
  ]
]
#place(right + horizon, dy: 7mm, dx: -5mm)[
  #figure(
    image("media_martin/full_example.png", height: 11cm),
    caption: [Komplettbeispiel, aus @GraphTrace2025]
  )
]





// ---------------------------------------------------------------------------
// Forschungsfragen
// ---------------------------------------------------------------------------

= Forschungsfragen
== Wie können Knoten und Beziehungen mit Quelldokumenten und Fundstellen verknüpft werden?
#red_box[
  Der Knowledge Graph in Form einer CSV-Datei enthält aktuell nur die Tupel (Entität 1, Relation, Entität 2) selbst. Damit ist nicht ersichtlich, woher die Informationen extrahiert wurden. #h(1fr)
]
#image("media_martin/kg_no-sources.png")

== Wie können Knoten und Beziehungen mit Quelldokumenten und Fundstellen verknüpft werden?
#green_box[
  Idealerweise sollte ein Verweis auf die Quelle von Informationen auch im KG gespeichert werden. #h(1fr)
]
#image("media_martin/kg_sources.png")
#white_box[
  - Wie werden Knowledge Graphen erstellt und wie kann der Vorgang modifiziert werden?
  - Wie genau können Quellenverweise sinnvollerweise aufgelöst werden?
]


#pagebreak()
== Wie wirken sich Veränderungen an der modularen Pipeline aus?

#align(center)[
  #image("media_felix/GraphTracePipelineTyp2.drawio.png", height: 5cm)
  #image("media_felix/GraphTracePipelineSubModTyp2.drawio.png", height: 5cm)
]

#pagebreak()

== Wie lässt sich die Leistungsfähigkeit von GraphTrace vor und nach den im Projekt vorgenommenen Weiterentwicklungen systematisch validieren?

#v(1em)
#set par(leading: 0.8em)

- *Antwortkorrektheit:* Überprüfung der sachlichen Richtigkeit und Vollständigkeit anhand von Referenzantworten.
- *Belegtreue:* Überprüfung der Zuordnung von Aussagen zu konkreten Quellen und Textstellen.
- *Retrieval-Qualität:* Bewertung der Identifikation relevanter Informationen und Zusammenhänge.
- *Laufzeit:* Messung der Verarbeitungsdauer einer Anfrage.
- Entwicklung einer reproduzierbaren Evaluationsmethodik anhand technischer Dokumentationen.
- Vergleich der ursprünglichen und weiterentwickelten Version von GraphTrace unter identischen Testbedingungen.

== Wie könnte der Fragenkatalog aufgebaut sein?
#v(0.6em)

#table(
  columns: (1.2fr, 2.5fr),
  inset: (x: 10pt, y: 8pt),
  align: left + horizon,
  stroke: (x: none, y: 0.5pt + luma(220)),
  fill: (x, y) => if y == 0 { rgb("#f0f4f8") } else if calc.odd(y) { luma(250) } else { white },
  
  table.header(
    text(weight: "bold", fill: rgb("#1e293b"))[Bestandteil],
    text(weight: "bold", fill: rgb("#1e293b"))[Beschreibung],
  ),
  
  [*Frage-ID*], [Eindeutige Identifikation der Testfrage],
  [*Frage*], [Technische Fragestellung],
  [*Referenzantworten*], [Eine oder mehrere zulässige Antworten],
  [*Kernaussagen*], [Erwartete sachliche Inhalte der Antwort],
  [*Referenzquellen*], [Dokumente, Kapitel, Seiten und konkrete Textstellen],
  [*Fragetyp*], [Single-Hop, Multi-Hop, Vergleich etc.],
  [*Schwierigkeit*], [Einfach, mittel oder komplex],
  [*Beantwortbarkeit*], [Anhand der Dokumentation beantwortbar oder nicht],
)


== Wie lässt sich nachvollziehen welche Graph-Pfade verwendet wurden?
#red_box[
  GraphTrace übergibt die ausgewählten Pfade als unnummerierte Python-Liste an
  das LLM, und die Ranking-Scores werden verworfen @GraphTrace2025. Danach
  ist nicht nachvollziehbar, *welcher Pfad die Antwort trägt*, welcher
  ignoriert wurde und ob die Antwort Aussagen *ohne Grundlage* enthält.
]

#align(center)[
  #_step[Frage] #_arrow #_step[Entitäten] #_arrow #_step[Pfadsuche] #_arrow
  #_step[Ranking] #_arrow #_step(hl: true)[Kontext] #_arrow #_step(hl: true)[Antwort]
]

#block(inset: (left: 1em), stroke: (left: 2pt + _uniblau))[
  *Inwieweit lässt sich nachvollziehen, welche der abgerufenen Graphpfade eine
  Antwort tatsächlich stützen, und wie verlässlich sind dafür Pfadzitate, die
  das LLM selbst angibt?*
]

#grid(
  columns: (1fr, 1fr),
  column-gutter: 1.2em,
  [
    - *Diagnose:* An welcher Stufe geht relevante Information verloren?
    - *Nutzung:* Welche Kontextpfade beeinflussen die Antwort überhaupt?
  ],
  [
    - *Treue:* Decken sich LLM-Zitate mit dem tatsächlichen Einfluss?
    - *Nebenwirkung:* Verändert das Zitieren die Antwortqualität?
  ],
)






// ---------------------------------------------------------------------------
// Stand des Projektes
// ---------------------------------------------------------------------------

= Stand des Projektes

== Docker
#block(width: 15.2cm)[
  - *Ziel:* GUI unter Windows und Linux starten, ohne Python oder Pakete lokal zu installieren.

  - *Image:* Enthält Python, Abhängigkeiten, GUI, Knowledge Graph und den Standard-Cross-Encoder. Das Modell im Image verkürzt den ersten Start, vergrößert aber den Download.

  - *Sicherheit:* Der API-Key wird nicht ins Image eingebaut, sondern beim Start über eine lokale `.env`-Datei übergeben.

  - *Stand:* Dockerfile und Compose-Datei sind vorbereitet. Plattformtests und Veröffentlichung als GHCR-Image stehen noch an.
]
#place(top + right, dy: -9mm, image("media_ben/mermaid-diagram-2026-12-14-001201.png", height: 12.5cm))


== GUI-Prototyp
#grid(
  columns: (1.1fr, 1fr),
  column-gutter: 1cm,
  [
    - Streamlit-App, Start per Doppelklick (`start_gui.bat`), gemeinsame
      Projekt-Umgebung

    - *Run:* Frage #sym.arrow Antwort, verwendete Pfade im Graphen,
      alle Zwischenschritte (Entitäten, Subqueries, Ranking-Scores, Prompt)
    - *KG-Explorer:* Umgebung beliebiger Entitäten
    - *Funktionen:* Pipeline-Schritte ein-/ausschaltbar #sym.arrow
      Ablationen direkt in der Oberfläche
    - KG aus CSV (Neo4j optional), LLM über AcademicCloud oder lokal
  ],[
    #image("media_bjoern/gui_explorer.png", height: 64mm)
    #image("media_bjoern/gui_funktionen.png", width: 112mm)
  ]
)

#pagebreak()
== Academic Cloud

  *Gpt 4o in Graphtrace*
  #image("media_felix/kg-llm-ir1.png", height: 6cm)
  #image("media_felix/kg-llm-ir2.png", height: 3cm)

#pagebreak()
#grid(
  columns: (1fr, 1fr),
  column-gutter: 1cm
)[
  *Approach 1: Strata*
  #image("media_felix/Strata.png", width: 12cm)
][
  #image("media_felix/StrataAutodiscovery.png", width: 12cm)
]
#pagebreak()
#image("media_felix/StrataRuntime.png",width: 25cm)
#pagebreak()
  *Approach 2: Accedemic Cloud*
    #image("media_felix/SaiaAPI.png", height: 10cm)

#pagebreak()
  *Model Vergleich*
    #image("media_felix/ModelComparison.png", height: 10cm)


== Knowledge Graphen
#grid(columns: (2fr, 1fr))[
  #white_box[
    *PDF Parsing:*
    - Docling
    - Beschreibung von Bildern über SmolVLM
    - Ausgabe
      - *Markdown*: gesamter Text als Kontext für Extraktion
      - *JSON*: Differenzierung einzelner Textelemente
  ]
][
  #image("media_martin/docling.png")
]


== Knowledge Graphen
#grid(columns: (2fr, 1fr))[
  #white_box[
    *PDF Parsing:*
    - Docling
    - Beschreibung von Bildern über SmolVLM
    - Ausgabe
      - *Markdown*: gesamter Text als Kontext für Extraktion
      - *JSON*: Differenzierung einzelner Textelemente
  ]

  #white_box[
    *KG Extraktion:*
    - Prototyp End-to-End Extraction
    - Deepseek V4 Flash (1M Token Context Window)
  ]
]
#place(top + right, dx: -15mm, box(stroke: 1pt)[
    #image("media_martin/source_referencing.png", height: 12cm)
  ]
)


== Knowledge Graphen
#box(stroke: 1pt, inset: 5mm, width: 100%)[
  ```md
  To drive the device from an external clock source, XTAL1 should be driven as shown in Figure 8-4. To run the device on an external clock, the CKSEL fuses must be programmed to '0000' (see Table 8-14).
  ```
]
#align(center)[#math.arrow.b]
#box(stroke: 1pt, inset: 5mm, width: 100%)[
  ```csv
  External clock source,   requires,               programming CKSEL fuses to '0000'  
  ATmega328P,              uses,                   XTAL1 for external clock source  
  XTAL1,                   should be driven for,   external clock source
  ```
]
#red_box[
  Die aktuelle End-to-End Extraktion weist eine schlechte Konkretisierung der Entitäten auf. #h(1fr)
]





// ---------------------------------------------------------------------------
// Ausblick
// ---------------------------------------------------------------------------

= Ausblick

== Nächste Schritte
+ *Trichteranalyse* mit den Referenzpfaden der QA-Daten #h(1fr) _bis 08.01._

+ *Prompt-Engineering KG:* erfolgreiche Extraktion des eigenen Knowledge Graphen #h(1fr) _bis 08.01._

+ *Quellen in GUI:* Anschauliche Darstellung referenzierter Quellen #h(1fr) _bis 15.01._

+ *Prompt-Varianten:* nummerierte Pfade, Pfad-Zitate

+ *Jede Aussage prüfen:* gestützt? zitiert? kausal (Leave-one-out)? #h(1fr) _bis 22.01._

+ GUI-Tab *„Erklärung“*: genutzte vs. ungenutzte Pfade

//+ *Auswertung* auf ca. 40 Fragen inkl. Fragen ohne Antwort im KG #h(1fr) _bis 03.02._

+ *Docker-Image* beim Release bauen und in der GitHub Container Registry (GHCR) veröffentlichen.

+ *Reproduzierbaren Testsatz* mit Referenzantworten und Quellenbelegen erstellen und modifiziertes GraphTrace Baselines vergleichen #h(1fr) _bis 03.02._

//== Ausblick: Erklärbarkeit in GraphTrace
//#table(
//  columns: (1fr, 1fr),
//  inset: 7mm,
//  stroke: 0.5pt + luma(190),
//  fill: (_, y) => if y == 0 { tubaf.colors.Uniblau.lighten(85%) },
//  align: horizon,
//  table.header[*Problem*][*Lösungsidee*],
//  [LLM als Bewerter ist selbst unsicher], [Stichprobe von Hand prüfen],
//  [Antworten schwanken trotz Temperatur 0], [Rauschgrenze durch Wiederholungen],
//  [Referenzpfad ist nicht der einzig richtige], [Trichter vorsichtig interpretieren],
//  [Zitieren kann die Antwort verändern], [Varianten mit/ohne Zitat vergleichen],
//)





// ---------------------------------------------------------------------------
// Diskussion & Fragen
// ---------------------------------------------------------------------------

= Diskussion & Fragen


#set text(size: 13pt)
#bibliography("../bibliography/references.bib", title: "Quellen")
