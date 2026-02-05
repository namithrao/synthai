import numpy as np
import pandas as pd
import re
from typing import List, Dict, Any
from synthai.backend.schemas import ExtractionResult, DistributionType

class DataSimulator:
    """
    Generates synthetic datasets based on extracted clinical metadata.
    """
    
    def __init__(self, n_samples: int = 100):
        self.n_samples = n_samples

    def generate_dataset(self, variables: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Takes a list of extracted variable summaries and generates a DataFrame.
        """
        data = {}
        
        for var in variables:
            # Use name for the header, fallback to ID
            header = var.get("name", var.get("id", "Unknown"))
            value_str = str(var.get("latest_value", ""))
            
            # 1. Infer Distribution
            dist_type, params = self._infer_distribution(value_str)
            
            # 2. Generate Samples
            if dist_type == DistributionType.NORMAL:
                samples = np.random.normal(params['mean'], params['sd'], self.n_samples)
            elif dist_type == DistributionType.CATEGORICAL:
                # Mock probabilities for now
                choices = [0, 1]
                p = [1 - params['prob'], params['prob']]
                samples = np.random.choice(choices, size=self.n_samples, p=p)
            elif dist_type == DistributionType.POISSON:
                samples = np.random.poisson(params['lam'], self.n_samples)
            else:
                # Default: Uniform random around a value
                try:
                    base = float(re.findall(r"[-+]?\d*\.\d+|\d+", value_str)[0])
                    samples = np.random.uniform(base * 0.9, base * 1.1, self.n_samples)
                except:
                    samples = np.random.choice(["A", "B"], self.n_samples)
            
            data["name"] = samples
            
        return pd.DataFrame(data)

    def _infer_distribution(self, value_text: str) -> (DistributionType, Dict[str, float]):
        """
        Parses text like '45 ± 10' or '88%' to determine distribution parameters.
        """
        # Normal: "mean ± sd" or "mean (sd)"
        match_normal = re.search(r"(\d+\.?\d*)\s*[±\(]\s*(\d+\.?\d*)\)?", value_text)
        if match_normal:
            return DistributionType.NORMAL, {
                'mean': float(match_normal.group(1)),
                'sd': float(match_normal.group(2))
            }
            
        # Categorical/Bernoulli: "88%" or "0.88"
        match_pct = re.search(r"(\d+\.?\d*)\s*%", value_text)
        if match_pct:
            return DistributionType.CATEGORICAL, {
                'prob': float(match_pct.group(1)) / 100.0
            }
            
        return DistributionType.FIXED, {}
