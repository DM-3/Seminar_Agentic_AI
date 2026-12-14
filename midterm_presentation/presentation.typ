#import "../TUBAF_typst_template/tubaf_template.typ" as tubaf
#import "slides_bjoern.typ" as bjoern


#show: tubaf.presentation.with(
  title: "Knowledge Graphen & GraphTrace",
  subtitle: [Projektseminar Informatik/Robotik\ Agentic AI WS 2026/27],
  author: "Prof. Dr.-Ing. Dr. h.c. Nick Nayme, Shorton Kreditz",
  bottom-text: [#tubaf.longdate(datetime.today())\ Wintersemester],
  lang: "de"
)

#outline(depth: 2)

== Einleitung
=== Knowledge Graphen & GraphTrace   // Martin
- Warum notwendig?
- Paper vorstellen

=== Forschungsfragen                 // individuell
- Wie können Knoten und Beziehungen mit Quelldokumenten und Fundstellen verknüpft werden?
- Wie lässt sich nachvollziehen welche Graph-Pfade verwendet wurden?
- Wie wirken sich Veränderungen an der modularen Pipeline aus?

#bjoern.forschungsfrage                // Björn


== Literaturrecherche                //...


== Stand des Projektes
=== Docker                           // Ben
=== GUI                              // Björn
#bjoern.gui
=== Academic Cloud Pipeline          // Felix
=== Knowledge Graphen                // Martin


== Ausblick                          // individuell
=== Probleme
=== Lösungsideen

#bjoern.ausblick                       // Björn


== Diskussion & Fragen



#{
  set heading(outlined: false)
  show heading.where(level: 1): it => heading(level: 2, it.body, outlined: true)
  set text(size: tubaf.sizes.small)
  bibliography("../bibliography/references.bib", title: "Quellen")
}
