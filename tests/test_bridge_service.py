import unittest
import networkx as nx
import json
import os
from pathlib import Path
from synthai.backend.app.services.simulation.bridge_service import BridgeService
from synthai.backend.app.schemas.models import DistributionType

class TestBridgeService(unittest.TestCase):
    def setUp(self):
        self.test_graph_path = Path("test_graph.graphml")
        g = nx.DiGraph()
        
        # Node 1: Age (Normal)
        evidence_age = json.dumps([{
            "original_name": "Age",
            "attributes": {"mean": 65, "sd": 10}
        }])
        g.add_node("C0001779", evidence=evidence_age)
        
        # Node 2: Gender (Categorical)
        # Assuming HierarchyManager flattened them into the parent node's evidence
        evidence_gender = json.dumps([
            {"original_name": "Gender", "value": "10 (40%)", "attributes": {"category": "Male"}},
            {"original_name": "Gender", "value": "15 (60%)", "attributes": {"category": "Female"}}
        ])
        g.add_node("C0079399", evidence=evidence_gender)
        
        nx.write_graphml(g, self.test_graph_path)
        
        # Dummy Registry
        self.bridge = BridgeService(self.test_graph_path)
        # Mocking registry to avoid loading file
        self.bridge.registry.mappings = {"C0001779": "AGE", "C0079399": "GENDER"}

    def tearDown(self):
        if self.test_graph_path.exists():
            os.remove(self.test_graph_path)

    def test_convert_to_config(self):
        config = self.bridge.convert_to_config(n_samples=500)
        
        self.assertEqual(config.n_samples, 500)
        self.assertEqual(len(config.variables), 2)
        
        # Check Age
        age = next(v for v in config.variables if v.name == "AGE")
        self.assertEqual(age.distribution_type, DistributionType.NORMAL)
        self.assertEqual(age.params["mean"], 65)
        
        # Check Gender
        gender = next(v for v in config.variables if v.name == "GENDER")
        self.assertEqual(gender.distribution_type, DistributionType.CATEGORICAL)
        probs = gender.params["probabilities"]
        self.assertAlmostEqual(probs["Male"], 0.4)
        self.assertAlmostEqual(probs["Female"], 0.6)

if __name__ == '__main__':
    unittest.main()
