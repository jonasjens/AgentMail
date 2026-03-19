"""Tests for knowledge graph."""

from pharmamind.research.knowledge_graph import KnowledgeEdge, KnowledgeGraph, KnowledgeNode


def test_add_and_retrieve_nodes():
    kg = KnowledgeGraph()

    kg.add_node(KnowledgeNode("c1", "compound", "Aspirin", {"smiles": "CC(=O)Oc1ccccc1C(=O)O"}))
    kg.add_node(KnowledgeNode("t1", "target", "COX-2", {"gene": "PTGS2"}))

    assert len(kg.nodes) == 2
    assert kg.nodes["c1"].name == "Aspirin"


def test_add_edge_and_get_neighbors():
    kg = KnowledgeGraph()

    kg.add_node(KnowledgeNode("c1", "compound", "Aspirin"))
    kg.add_node(KnowledgeNode("t1", "target", "COX-2"))
    kg.add_edge(KnowledgeEdge("c1", "t1", "inhibits", 0.95))

    neighbors = kg.get_neighbors("c1")
    assert len(neighbors) == 1
    assert neighbors[0].name == "COX-2"


def test_find_paths():
    kg = KnowledgeGraph()

    kg.add_node(KnowledgeNode("c1", "compound", "Aspirin"))
    kg.add_node(KnowledgeNode("t1", "target", "COX-2"))
    kg.add_node(KnowledgeNode("d1", "disease", "Inflammation"))

    kg.add_edge(KnowledgeEdge("c1", "t1", "inhibits"))
    kg.add_edge(KnowledgeEdge("t1", "d1", "associated_with"))

    paths = kg.find_paths("c1", "d1")
    assert len(paths) == 1
    assert paths[0] == ["c1", "t1", "d1"]


def test_statistics():
    kg = KnowledgeGraph()

    kg.add_node(KnowledgeNode("c1", "compound", "A"))
    kg.add_node(KnowledgeNode("c2", "compound", "B"))
    kg.add_node(KnowledgeNode("t1", "target", "X"))
    kg.add_edge(KnowledgeEdge("c1", "t1", "inhibits"))
    kg.add_edge(KnowledgeEdge("c2", "t1", "activates"))

    stats = kg.get_statistics()
    assert stats["total_nodes"] == 3
    assert stats["total_edges"] == 2
    assert stats["node_types"]["compound"] == 2
