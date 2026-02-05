import unittest
import pandas as pd
import numpy as np
from synthai.backend.app.schemas.models import SimulationConfig, VariableDefinition, DistributionType
from synthai.backend.app.services.simulation.data_simulator import DataSimulator

class TestDataSimulatorCorrelated(unittest.TestCase):
    def test_generate_correlated(self):
        # Config: Two normal variables with 0.9 correlation
        config = SimulationConfig(
            n_samples=5000,
            variables=[
                VariableDefinition(
                    cui="V1", name="VarA", distribution_type=DistributionType.NORMAL,
                    params={"mean": 0, "std": 1}
                ),
                VariableDefinition(
                    cui="V2", name="VarB", distribution_type=DistributionType.NORMAL,
                    params={"mean": 0, "std": 1}
                )
            ],
            correlation_matrix={
                "VarA": {"VarB": 0.9}
            }
        )
        
        sim = DataSimulator(config)
        df = sim.generate()
        
        # Verify Columns
        self.assertIn("VarA", df.columns)
        self.assertIn("VarB", df.columns)
        
        # Calculate Correlation
        corr = df["VarA"].corr(df["VarB"])
        print(f"Measured Correlation: {corr}")
        
        # Should be close to 0.9
        self.assertTrue(0.85 < corr < 0.95, f"Correlation {corr} is not close to 0.9")

    def test_correlated_categorical(self):
        # Config: Continuous correlated with Categorical?
        # Gaussian Copula works for this implicitly via latent variable Z.
        # Let's test if we can generate it without crashing.
        config = SimulationConfig(
            n_samples=100,
            variables=[
                VariableDefinition(
                    cui="V1", name="Age", distribution_type=DistributionType.NORMAL,
                    params={"mean": 50, "std": 10}
                ),
                VariableDefinition(
                    cui="V2", name="Group", distribution_type=DistributionType.CATEGORICAL,
                    params={"probabilities": {"A": 0.5, "B": 0.5}}
                )
            ],
            correlation_matrix={
                "Age": {"Group": 0.5} 
                # Note: Correlation with categorical is distinct, 
                # here it means correlation with the underlying latent variable of Group.
            }
        )
        sim = DataSimulator(config)
        df = sim.generate()
        self.assertEqual(len(df), 100)
        
if __name__ == '__main__':
    unittest.main()
