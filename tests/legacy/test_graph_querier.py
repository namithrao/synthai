import pytest
from unittest.mock import patch, MagicMock
import networkx as nx
from synthai.graph_querier.graph_querier import GraphQuerier

@patch('synthai.graph_querier.graph_querier.EntityLinker')
def test_query_graph(mock_linker_cls):
    # Setup mock graph
    G = nx.DiGraph()
    G.add_node("Aspirin", type="Drug", cui="C0004057")
    G.add_node("Myocardial Infarction", type="Condition", cui="C0027051", 
               statistical_metadata={"risk_reduction": "20%"})
    G.add_edge("Aspirin", "Myocardial Infarction", type="prevents")
    
    # Setup mock linker
    mock_linker = mock_linker_cls.return_value
    mock_linker.link_entities.side_effect = lambda x: [
        {"canonical_name": "Aspirin", "cui": "C0004057"}
    ] if x == "Aspirin" else []
    
    # Initialize Querier with the mock graph (usually it loads from file, but we can pass it)
    querier = GraphQuerier(graph=G)
    
    # Query
    results = querier.query_variables(intervention="Aspirin")
    
    assert len(results) > 0
    assert results[0]["name"] == "Myocardial Infarction"
    assert results[0]["statistical_metadata"]["risk_reduction"] == "20%"
