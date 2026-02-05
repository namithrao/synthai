import networkx as nx
from typing import List, Optional
from synthai.backend.schemas import Entity, Relationship, Claim, ConsensusType
from synthai.backend.services.graph.consensus_manager import ConsensusManager

class GraphManager:
    """
    Manages a NetworkX graph with Evidence Accumulation logic.
    """
    def __init__(self):
        self.graph = nx.DiGraph()

    def upsert_entity(self, entity: Entity):
        """
        Adds or updates an entity in the graph.
        """
        if self.graph.has_node(entity.id):
            existing_data = self.graph.nodes[entity.id]
            if entity.aliases:
                current_aliases = set(existing_data.get('aliases', []))
                current_aliases.update(entity.aliases)
                existing_data['aliases'] = list(current_aliases)
            if entity.metadata:
                current_meta = existing_data.get('metadata', {})
                current_meta.update(entity.metadata)
                existing_data['metadata'] = current_meta
        else:
            self.graph.add_node(entity.id, **entity.model_dump())

    def add_claim(self, source_id: str, target_id: str, claim: Claim):
        """
        Adds a claim to an edge, creating the edge if it doesn't exist.
        """
        if not self.graph.has_edge(source_id, target_id):
            self.graph.add_edge(source_id, target_id, claims=[], consensus=ConsensusType.SINGLE_SOURCE)
        
        self.graph[source_id][target_id]['claims'].append(claim)
        
        claims = self.graph[source_id][target_id]['claims']
        self.graph[source_id][target_id]['consensus'] = ConsensusManager.determine_consensus(claims)

    def add_variable_evidence(self, variable_id: str, evidence: dict):
        """
        Appends a piece of evidence (value, source, etc.) to a variable node.
        """
        if not self.graph.has_node(variable_id):
            self.graph.add_node(variable_id, entity_type="Variable", evidence=[])
        
        node_data = self.graph.nodes[variable_id]
        if 'evidence' not in node_data:
            node_data['evidence'] = []
            
        node_data['evidence'].append(evidence)

    def add_relationship_evidence(self, source_id: str, relationship_text: str, source_metadata: dict):
        """
        Stores a discovered relationship string on the source node.
        """
        if not self.graph.has_node(source_id):
             self.graph.add_node(source_id, entity_type="Variable", relationships=[])
        
        node_data = self.graph.nodes[source_id]
        if 'relationships' not in node_data:
            node_data['relationships'] = []
        
        rel_data = {"text": relationship_text, **source_metadata}
        node_data['relationships'].append(rel_data)

    def get_graph(self) -> nx.DiGraph:
        return self.graph

    def to_graphml_compatible(self) -> nx.DiGraph:
        import json
        g = nx.DiGraph()
        
        for node, data in self.graph.nodes(data=True):
            clean_data = {}
            for k, v in data.items():
                if v is None:
                    clean_data[k] = ""
                elif isinstance(v, (dict, list)):
                    clean_data[k] = json.dumps(v)
                else:
                    clean_data[k] = str(v)
            g.add_node(str(node), **clean_data)
            
        for u, v, data in self.graph.edges(data=True):
            clean_data = {}
            for k, val in data.items():
                if val is None:
                    clean_data[k] = ""
                elif isinstance(val, (dict, list)):
                    if k == 'claims':
                        clean_data[k] = json.dumps([c.model_dump() if hasattr(c, 'model_dump') else str(c) for c in val])
                    else:
                        clean_data[k] = json.dumps(val)
                else:
                    clean_data[k] = str(val)
            g.add_edge(str(u), str(v), **clean_data)
            
        return g
