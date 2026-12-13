"""Knowledge graph backends for the GUI.

GraphTRACE originally needs a running Neo4j database. To make the GUI easy to
start, the KG can alternatively be loaded straight from the CSV file
(columns ``n, r, m`` = head, relation, tail) into memory with NetworkX.

Both backends offer the same interface:

    check_entities(entities)          -> (found, missing)
    find_paths(entities)              -> list of paths
    neighbourhood(nodes, hops, max_n) -> list of (head, relation, tail) triples
    node_names()                      -> sorted list of all entity names
    hub_nodes(k)                      -> the k best-connected entities
    stats()                           -> dict with node / edge counts

A *path* has the same format as in GraphTRACE.py:
    [node_0, "relation ->", node_1, "relation <-", node_2, ...]
"->" means node_i -> node_i+1, "<-" means node_i+1 -> node_i.

The CSV backend reproduces the semantics of the Neo4j queries in GraphTRACE.py:
- an entity is "found" if a node with exactly that name exists,
- paths are all *shortest* paths between every pair of found entities,
  ignoring edge direction (Cypher ``allShortestPaths((e1)-[*]-(e2))``),
- parallel edges between two nodes yield separate paths, as in Neo4j,
- a path and its reverse are counted once (``reverse_path`` + ``min``).
Difference: the number of paths per entity pair is capped
(``max_paths_per_pair``), because hub nodes can produce thousands of paths.
"""

import itertools
from collections import defaultdict, deque

import networkx as nx
import pandas as pd

from graphtrace_import import gt


class CsvGraph:
    """In-memory knowledge graph built from a triple CSV file."""

    name = "CSV (NetworkX)"

    def __init__(self, csv_path, max_paths_per_pair=200):
        self.csv_path = str(csv_path)
        self.max_paths_per_pair = max_paths_per_pair

        df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
        df.columns = [c.strip().lower() for c in df.columns]
        if not {"n", "r", "m"} <= set(df.columns):
            raise ValueError(f"{csv_path}: expected columns n, r, m, got {list(df.columns)}")
        df = df[(df["n"] != "") & (df["m"] != "")].drop_duplicates(subset=["n", "r", "m"])

        # (head, tail) -> list of relation types; mirrors MERGE in Neo4j
        self.edge_types = defaultdict(list)
        self.graph = nx.Graph()          # undirected, for shortest paths
        for head, rel, tail in df[["n", "r", "m"]].itertuples(index=False):
            self.edge_types[(head, tail)].append(rel)
            self.graph.add_node(head)
            self.graph.add_node(tail)
            if head != tail:
                self.graph.add_edge(head, tail)
        self.num_triples = len(df)

    # -- interface -----------------------------------------------------------

    def stats(self):
        return {"Knoten": self.graph.number_of_nodes(),
                "Tripel": self.num_triples,
                "Quelle": self.csv_path}

    def node_names(self):
        return sorted(self.graph.nodes)

    def hub_nodes(self, k=10):
        """The k nodes with the most neighbours."""
        return [n for n, _ in sorted(self.graph.degree, key=lambda x: -x[1])[:k]]

    def check_entities(self, entities):
        found = [e for e in entities if e in self.graph]
        missing = [e for e in entities if e not in self.graph]
        return found, missing

    def find_paths(self, entities):
        paths = set()
        unique = list(dict.fromkeys(entities))
        for e1, e2 in itertools.combinations(unique, 2):
            try:
                node_paths = nx.all_shortest_paths(self.graph, e1, e2)
                count = 0
                for node_path in node_paths:
                    for full_path in self._expand_relations(node_path):
                        reversed_path = gt.reverse_path(full_path)
                        paths.add(min(tuple(full_path), reversed_path))
                        count += 1
                        if count >= self.max_paths_per_pair:
                            break
                    if count >= self.max_paths_per_pair:
                        break
            except nx.NetworkXNoPath:
                continue
        return [list(p) for p in paths]

    def neighbourhood(self, nodes, hops=1, max_nodes=50):
        """Triples among ``nodes`` plus their neighbours up to ``hops`` away."""
        start = [n for n in nodes if n in self.graph]
        selected = list(dict.fromkeys(start))
        seen = set(selected)
        queue = deque((n, 0) for n in selected)
        while queue and len(selected) < max_nodes:
            node, depth = queue.popleft()
            if depth >= hops:
                continue
            for nb in self.graph.neighbors(node):
                if nb not in seen:
                    seen.add(nb)
                    selected.append(nb)
                    queue.append((nb, depth + 1))
                    if len(selected) >= max_nodes:
                        break
        return self.triples_between(selected)

    def triples_between(self, nodes):
        node_set = set(nodes)
        triples = []
        for node in node_set:
            for nb in self.graph.neighbors(node):
                if nb in node_set:
                    for rel in self.edge_types.get((node, nb), []):
                        triples.append((node, rel, nb))
            for rel in self.edge_types.get((node, node), []):
                triples.append((node, rel, node))
        return triples

    def close(self):
        pass

    # -- helpers -------------------------------------------------------------

    def _expand_relations(self, node_path):
        """Yield GraphTRACE-style paths for one node sequence (all parallel edges)."""
        hop_options = []
        for a, b in zip(node_path, node_path[1:]):
            options = [f"{rel} ->" for rel in self.edge_types.get((a, b), [])]
            options += [f"{rel} <-" for rel in self.edge_types.get((b, a), [])]
            hop_options.append(options)
        for combo in itertools.product(*hop_options):
            full_path = []
            for node, rel in zip(node_path, combo):
                full_path += [node, rel]
            full_path.append(node_path[-1])
            yield full_path


class Neo4jGraph:
    """Neo4j backend; uses the original query functions of GraphTRACE.py."""

    name = "Neo4j"

    def __init__(self, uri, user, password):
        from neo4j import GraphDatabase
        self.uri = uri
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.driver.verify_connectivity()

    def stats(self):
        with self.driver.session() as s:
            nodes = s.run("MATCH (n) RETURN count(n) AS c").single()["c"]
            rels = s.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        return {"Knoten": nodes, "Tripel": rels, "Quelle": self.uri}

    def node_names(self):
        with self.driver.session() as s:
            return sorted(r["name"] for r in
                          s.run("MATCH (n) WHERE n.name IS NOT NULL RETURN n.name AS name"))

    def hub_nodes(self, k=10):
        """The k nodes with the most relationships."""
        with self.driver.session() as s:
            return [r["name"] for r in s.run(
                "MATCH (n)--() RETURN n.name AS name, count(*) AS deg "
                "ORDER BY deg DESC LIMIT $k", k=k)]

    def check_entities(self, entities):
        return gt.check_entities_in_kg(entities, self.driver)

    def find_paths(self, entities):
        return gt.find_paths_between_entities(entities, self.driver)

    def neighbourhood(self, nodes, hops=1, max_nodes=50):
        selected = list(dict.fromkeys(nodes))
        frontier = list(selected)
        with self.driver.session() as s:
            for _ in range(hops):
                if not frontier or len(selected) >= max_nodes:
                    break
                rows = s.run("MATCH (a)--(b) WHERE a.name IN $names "
                             "RETURN DISTINCT b.name AS name LIMIT $lim",
                             names=frontier, lim=max_nodes * 4)
                new = [r["name"] for r in rows if r["name"] not in selected]
                new = new[:max(0, max_nodes - len(selected))]
                selected += new
                frontier = new
        return self.triples_between(selected)

    def triples_between(self, nodes):
        with self.driver.session() as s:
            rows = s.run("MATCH (a)-[r]->(b) WHERE a.name IN $names AND b.name IN $names "
                         "RETURN a.name AS h, r.type AS r, b.name AS t LIMIT 2000",
                         names=list(nodes))
            return [(row["h"], row["r"], row["t"]) for row in rows]

    def close(self):
        self.driver.close()
