// Folien von Björn: GUI, Forschungsfrage, Ausblick.
// Eingebunden in presentation.typ über
//   #import "slides_bjoern.typ" as bjoern
//   #bjoern.forschungsfrage  /  #bjoern.gui  /  #bjoern.ausblick
// Jede Folie steht auf einer eigenen Seite und trägt ihren eigenen Titel
// (gleiche Größe und Farbe wie die Überschriften des TUBAF-Templates).

#import "../TUBAF_typst_template/tubaf_template.typ" as tubaf

#let _blau = tubaf.colors.Dunkelblau
#let _uniblau = tubaf.colors.Uniblau

#let _slide(title, body) = {
  pagebreak(weak: true)
  v(0.5em)
  text(size: tubaf.sizes.title, fill: _blau, title)
  v(0.6em)
  set text(size: 13pt)
  set list(spacing: 0.65em)
  body
  pagebreak(weak: true)  // following content starts on a new slide
}

// kleiner Kasten für die Pipeline-Grafik
#let _step(body, hl: false) = box(
  fill: if hl { _uniblau.lighten(80%) } else { luma(242) },
  stroke: if hl { 1pt + _uniblau } else { 0.6pt + luma(170) },
  inset: (x: 7pt, y: 6pt),
  radius: 3pt,
  text(size: 11pt, body),
)
#let _arrow = text(size: 13pt, fill: luma(120))[→]


// ---------------------------------------------------------------------------
// Folie 1: Forschungsfrage (Einleitung, nach den gemeinsamen Forschungsfragen)
// ---------------------------------------------------------------------------

#let forschungsfrage = _slide[Forschungsfrage: Vom Graphpfad zur Antwort][
  #tubaf.important(lang: "de")[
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
]


// ---------------------------------------------------------------------------
// Folie 2: GUI (Stand des Projektes)
// ---------------------------------------------------------------------------

#let gui = _slide[Stand: GUI-Prototyp][
  #grid(
    columns: (0.9fr, 1.25fr),
    column-gutter: 1em,
    [
      - Streamlit-App, Start per Doppelklick (`start_gui.bat`), gemeinsame
        Projekt-Umgebung
      - *Run:* Frage #sym.arrow Antwort, verwendete Pfade im Graphen,
        alle Zwischenschritte (Entitäten, Subqueries, Ranking-Scores, Prompt)
      - *KG-Explorer:* Umgebung beliebiger Entitäten
      - *Funktionen:* Pipeline-Schritte ein-/ausschaltbar #sym.arrow
        Ablationen direkt in der Oberfläche
      - KG aus CSV (Neo4j optional), LLM über AcademicCloud oder lokal
    ],
    [
      #align(center, stack(
        spacing: 3mm,
        image("media_bjoern/gui_explorer.png", height: 64mm),
        image("media_bjoern/gui_funktionen.png", width: 112mm),
      ))
    ],
  )
]


// ---------------------------------------------------------------------------
// Folie 3: Ausblick (eigener Teil)
// ---------------------------------------------------------------------------

#let ausblick = _slide[Ausblick: Erklärbarkeit in GraphTrace][
  #grid(
    columns: (1fr, 1.1fr),
    column-gutter: 1.4em,
    [
      *Nächste Schritte*
      #set enum(spacing: 0.6em)
      + *Trichteranalyse* mit den Referenzpfaden der QA-Daten #h(1fr) _bis 08.01._
      + *Prompt-Varianten:* nummerierte Pfade, Pfad-Zitate
      + *Jede Aussage prüfen:* gestützt? zitiert? kausal (Leave-one-out)? #h(1fr) _bis 22.01._
      + GUI-Tab *„Erklärung“*: genutzte vs. ungenutzte Pfade
      + *Auswertung* auf ca. 40 Fragen inkl. Fragen ohne Antwort im KG #h(1fr) _bis 03.02._
    ],
    [
      *Probleme #sym.arrow Lösungsideen*
      #set text(size: 11.5pt)
      #table(
        columns: (1fr, 1fr),
        inset: 5pt,
        stroke: 0.5pt + luma(190),
        fill: (_, y) => if y == 0 { _uniblau.lighten(85%) },
        table.header[*Problem*][*Lösungsidee*],
        [LLM als Bewerter ist selbst unsicher], [Stichprobe von Hand prüfen],
        [Antworten schwanken trotz Temperatur 0], [Rauschgrenze durch Wiederholungen],
        [Referenzpfad ist nicht der einzig richtige], [Trichter vorsichtig interpretieren],
        [Zitieren kann die Antwort verändern], [Varianten mit/ohne Zitat vergleichen],
      )
    ],
  )
]
