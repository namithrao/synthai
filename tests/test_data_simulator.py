import unittest
import pandas as pd
import numpy as np
from synthai.backend.app.schemas.models import SimulationConfig, VariableDefinition, DistributionType
from synthai.backend.app.services.simulation.data_simulator import DataSimulator

class TestDataSimulator(unittest.TestCase):
    def test_generate_independent(self):
        config = SimulationConfig(
            n_samples=1000,
            variables=[
                VariableDefinition(
                    cui="C1", name="Age", distribution_type=DistributionType.NORMAL,
                    params={"mean": 50, "std": 5}
                ),
                VariableDefinition(
                    cui="C2", name="Gender", distribution_type=DistributionType.CATEGORICAL,
                    params={"probabilities": {"M": 0.5, "F": 0.5}}
                )
            ]
        )
        
        sim = DataSimulator(config)
        df = sim.generate()
        
        self.assertEqual(len(df), 1000)
        self.assertIn("Age", df.columns)
        self.assertIn("Gender", df.columns)
        
        # Check Stats
        mean_age = df["Age"].mean()
        self.assertTrue(48 < mean_age < 52, f"Mean age {mean_age} not close to 50")
        
        gender_counts = df["Gender"].value_counts(normalize=True)
        self.assertTrue(0.45 < gender_counts["M"] < 0.55)

if __name__ == '__main__':
    unittest.main()
