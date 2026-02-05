import pytest
import networkx as nx
from .graph_manager import GraphManager

def test_graph_manager_init():
    gm = GraphManager()
    assert isinstance(gm.graph, nx.DiGraph)

def test_add_node():
    gm = GraphManager()
    gm.add_node("Aspirin", type="Drug")
    assert "Aspirin" in gm.graph.nodes
    assert gm.graph.nodes["Aspirin"]["type"] == "Drug"

def test_add_edge():
    gm = GraphManager()
    gm.add_node("Aspirin", type="Drug")
    gm.add_node("heart attack", type="Condition")
    gm.add_edge("Aspirin", "heart attack", type="prevents")
    assert gm.graph.has_edge("Aspirin", "heart attack")
    assert gm.graph.edges[("Aspirin", "heart attack")]["type"] == "prevents"

def test_get_graph():
    gm = GraphManager()
    graph = gm.get_graph()
    assert isinstance(graph, nx.DiGraph)