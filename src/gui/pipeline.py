"""GraphTRACE for a single question, with switchable steps.

``GraphTRACE()`` in GraphTRACE.py processes whole QA data sets and writes CSV
files. The GUI needs one question at a time and every intermediate result, so
``run_query`` repeats the body of that loop step by step, reusing the original
helper functions and prompts:

    1. entity extraction            (LLM, gt.json_chat + gt.ENTITY_SYSTEM_PROMPT)
    2. subquery generation          (LLM, gt.json_chat + gt.SUBQUERY_SYSTEM_PROMPT)
    3. entity lookup in the KG      (backend.check_entities)
    4. path search between entities (backend.find_paths)
    5. path ranking per subquery    (gt.rank_paths_by_relevance, cross-encoder)
    6. answer generation            (LLM, gt.chat_text + gt.ANSWER_PROMPT_TEMPLATE)

With all switches on and the same parameters, the result equals one row of
GraphTRACE(). The switches change the pipeline as follows:

    use_subqueries = False  -> no LLM call in step 2; the question itself is the
                               only "subquery" for the ranking
    use_ranking    = False  -> no cross-encoder; the first ``max_unranked_paths``
                               paths (sorted by length) become the context
    generate_answer = False -> step 6 is skipped (retrieval only)
"""

import time
from dataclasses import asdict, dataclass, field

from graphtrace_import import gt


@dataclass
class PipelineResult:
    """Everything the GUI shows about one GraphTRACE run."""

    question: str
    extracted_entities: list = field(default_factory=list)
    found_entities: list = field(default_factory=list)
    missing_entities: list = field(default_factory=list)
    subqueries: list = field(default_factory=list)
    all_paths: list = field(default_factory=list)
    # one entry per subquery: {"subquery": str, "ranked": [(score|None, path)]}
    ranking: list = field(default_factory=list)
    final_paths: list = field(default_factory=list)
    answer_prompt: str = ""
    answer: str = ""
    timings: dict = field(default_factory=dict)   # step -> seconds
    warnings: list = field(default_factory=list)
    config: dict = field(default_factory=dict)    # snapshot of the switches used

    def to_dict(self):
        return asdict(self)


def run_query(question, cfg, client, model, backend, cross_encoder=None,
              progress=None):
    """Run GraphTRACE on one question.

    Args:
        question: natural language question.
        cfg: configuration dict (see settings_store.DEFAULTS).
        client, model: OpenAI-compatible client and model name (gt.build_client).
        backend: CsvGraph or Neo4jGraph (graph_backend.py).
        cross_encoder: sentence_transformers CrossEncoder; only needed if
            cfg["use_ranking"] is True.
        progress: optional callback ``progress(step_label, detail)`` for the UI.

    Returns:
        PipelineResult
    """
    report = progress or (lambda step, detail="": None)
    res = PipelineResult(question=question, config={
        k: cfg[k] for k in ("use_subqueries", "use_ranking", "generate_answer",
                            "top_k", "graph_backend", "kg_csv", "llm_provider")})
    res.config["llm_model"] = model

    def timed(step, fn):
        t0 = time.time()
        value = fn()
        res.timings[step] = round(time.time() - t0, 2)
        return value

    # 1) Entity extraction --------------------------------------------------
    report("Entitäten extrahieren", "LLM-Aufruf …")
    res.extracted_entities = timed("Entitäten (LLM)", lambda: gt.json_chat(
        client, model, gt.ENTITY_SYSTEM_PROMPT, question, "entities",
        cfg["entities_max_tokens"], cfg["temperature"], cfg["max_attempts"]))
    if not res.extracted_entities:
        res.warnings.append("Das LLM hat keine Entitäten geliefert.")
    report("Entitäten extrahieren", ", ".join(res.extracted_entities) or "–")

    # 2) Subqueries ----------------------------------------------------------
    if cfg["use_subqueries"]:
        report("Subqueries erzeugen", "LLM-Aufruf …")
        res.subqueries = timed("Subqueries (LLM)", lambda: gt.json_chat(
            client, model, gt.SUBQUERY_SYSTEM_PROMPT, question, "subqueries",
            cfg["subquery_max_tokens"], cfg["temperature"], cfg["max_attempts"]))
        if not res.subqueries:
            res.warnings.append("Keine Subqueries erhalten. Wie im Original wird "
                                "dann kein Pfad als Kontext ausgewählt.")
    else:
        res.subqueries = [question]
    report("Subqueries erzeugen", f"{len(res.subqueries)} Subquery(s)")

    # 3) Entity lookup -------------------------------------------------------
    report("Entitäten im KG suchen", "")
    res.found_entities, res.missing_entities = timed(
        "Entitäten im KG", lambda: backend.check_entities(res.extracted_entities))
    report("Entitäten im KG suchen",
           f"{len(res.found_entities)} gefunden, {len(res.missing_entities)} fehlen")
    if len(res.found_entities) < 2:
        res.warnings.append("Weniger als zwei Entitäten im KG gefunden. Ohne "
                            "zwei Endpunkte gibt es keine Pfade.")

    # 4) Path search ---------------------------------------------------------
    report("Pfade suchen", "")
    res.all_paths = timed("Pfadsuche", lambda: backend.find_paths(res.found_entities))
    report("Pfade suchen", f"{len(res.all_paths)} Pfade")

    # 5) Ranking / selection -------------------------------------------------
    seen = set()

    def add_final(path):
        key = tuple(path)
        if key not in seen:
            seen.add(key)
            res.final_paths.append(path)

    if cfg["use_ranking"] and res.all_paths:
        report("Pfade ranken", "Cross-Encoder …")
        t0 = time.time()
        for subquery in res.subqueries:
            ranked = gt.rank_paths_by_relevance(subquery, res.all_paths, cross_encoder,
                                                top_k=cfg["top_k"], return_scores=True)
            res.ranking.append({"subquery": subquery, "ranked": ranked})
            for _, path in ranked:
                add_final(path)
        res.timings["Ranking (Cross-Encoder)"] = round(time.time() - t0, 2)
    elif res.all_paths:
        for path in sorted(res.all_paths, key=len)[:cfg["max_unranked_paths"]]:
            add_final(path)
        res.ranking.append({"subquery": "(Ranking deaktiviert)",
                            "ranked": [(None, p) for p in res.final_paths]})
    report("Pfade ranken", f"{len(res.final_paths)} Pfade im Kontext")

    # 6) Answer --------------------------------------------------------------
    res.answer_prompt = gt.ANSWER_PROMPT_TEMPLATE.format(context=res.final_paths,
                                                         query=question)
    if cfg["generate_answer"]:
        report("Antwort generieren", "LLM-Aufruf …")
        answer = timed("Antwort (LLM)", lambda: gt.chat_text(
            client, model, gt.ANSWER_SYSTEM_PROMPT, res.answer_prompt,
            cfg["answer_max_tokens"], cfg["temperature"]))
        res.answer = answer or ""
        if not answer:
            res.warnings.append("Das LLM hat keine Antwort geliefert.")
        report("Antwort generieren", "fertig")

    res.timings["Gesamt"] = round(sum(res.timings.values()), 2)
    return res


# ---------------------------------------------------------------------------
# Helpers for display
# ---------------------------------------------------------------------------

def path_to_triples(path):
    """[a, "r ->", b, "s <-", c] -> [(a, r, b), (c, s, b)] (head, relation, tail)."""
    triples = []
    for i in range(0, len(path) - 2, 2):
        rel = path[i + 1]
        rel_type, _, arrow = rel.rpartition(" ")
        if arrow == "<-":
            triples.append((path[i + 2], rel_type, path[i]))
        else:
            triples.append((path[i], rel_type or rel, path[i + 2]))
    return triples


def path_to_text(path):
    """Readable one-line form: a -[r]-> b <-[s]- c"""
    parts = [str(path[0])]
    for i in range(1, len(path) - 1, 2):
        rel_type, _, arrow = path[i].rpartition(" ")
        if arrow == "<-":
            parts.append(f"<-[{rel_type}]-")
        else:
            parts.append(f"-[{rel_type or path[i]}]->")
        parts.append(str(path[i + 1]))
    return " ".join(parts)
