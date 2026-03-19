"""Knowledge graph for connecting entities across the platform."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class KnowledgeNode:
    id: str
    entity_type: str  # compound, target, disease, trial, publication
    name: str
    properties: dict = field(default_factory=dict)


@dataclass
class KnowledgeEdge:
    source_id: str
    target_id: str
    relationship: str  # binds_to, treats, associated_with, tested_in, published_in
    weight: float = 1.0
    evidence: dict = field(default_factory=dict)


class KnowledgeGraph:
    """In-memory knowledge graph for entity relationship analysis.

    In production, this would be backed by Neo4j or Amazon Neptune.
    """

    def __init__(self):
        self.nodes: dict[str, KnowledgeNode] = {}
        self.edges: list[KnowledgeEdge] = []
        self._adjacency: dict[str, list[KnowledgeEdge]] = {}

    def add_node(self, node: KnowledgeNode) -> None:
        self.nodes[node.id] = node
        if node.id not in self._adjacency:
            self._adjacency[node.id] = []

    def add_edge(self, edge: KnowledgeEdge) -> None:
        self.edges.append(edge)
        if edge.source_id not in self._adjacency:
            self._adjacency[edge.source_id] = []
        self._adjacency[edge.source_id].append(edge)

    def get_neighbors(self, node_id: str, relationship: Optional[str] = None) -> list[KnowledgeNode]:
        """Get all nodes connected to the given node."""
        if node_id not in self._adjacency:
            return []

        neighbors = []
        for edge in self._adjacency[node_id]:
            if relationship and edge.relationship != relationship:
                continue
            target = self.nodes.get(edge.target_id)
            if target:
                neighbors.append(target)
        return neighbors

    def find_paths(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 4,
    ) -> list[list[str]]:
        """Find all paths between two nodes up to max_depth."""
        paths = []
        self._dfs(source_id, target_id, [], set(), max_depth, paths)
        return paths

    def _dfs(
        self,
        current: str,
        target: str,
        path: list[str],
        visited: set,
        max_depth: int,
        results: list[list[str]],
    ) -> None:
        if len(path) > max_depth:
            return
        if current == target:
            results.append(path + [current])
            return
        if current in visited:
            return

        visited.add(current)
        path.append(current)

        for edge in self._adjacency.get(current, []):
            self._dfs(edge.target_id, target, path.copy(), visited.copy(), max_depth, results)

    def query_subgraph(
        self,
        entity_type: str,
        filters: dict,
    ) -> list[KnowledgeNode]:
        """Query nodes by type and properties."""
        results = []
        for node in self.nodes.values():
            if node.entity_type != entity_type:
                continue
            match = all(
                node.properties.get(k) == v for k, v in filters.items()
            )
            if match:
                results.append(node)
        return results

    def get_statistics(self) -> dict:
        type_counts = {}
        for node in self.nodes.values():
            type_counts[node.entity_type] = type_counts.get(node.entity_type, 0) + 1

        rel_counts = {}
        for edge in self.edges:
            rel_counts[edge.relationship] = rel_counts.get(edge.relationship, 0) + 1

        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": type_counts,
            "relationship_types": rel_counts,
        }
