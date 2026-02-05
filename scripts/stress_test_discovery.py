import os
import sys
from typing import List

# Ensure backend is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from synthai.backend.services.discovery.discovery_service import DiscoveryService
from synthai.backend.services.discovery.pico_decomposer import PICODecomposer

def stress_test():
    hypotheses = [
        "Does dual plating improve healing time in distal femur fractures compared to lateral plating?",
        "Does statin therapy reduce stroke risk in patients over 65 with hypertension?",
        "Does metformin improve 5-year survival in patients with stage III pancreatic cancer?"
    ]
    
    discovery = DiscoveryService()
    decomposer = PICODecomposer()
    
    print("--- Discovery Stress Test ---\n")
    
    for i, hypothesis in enumerate(hypotheses):
        print(f"Test Case {i+1}: {hypothesis}")
        
        # 1. PICO Decomposition
        pico = decomposer.decompose(hypothesis)
        print(f"  P: {pico.population}")
        print(f"  I: {pico.intervention}")
        print(f"  C: {pico.comparison}")
        print(f"  O: {pico.outcome}")
        
        # 2. Run Discovery (Limited to 3 papers for speed)
        results = discovery.run_discovery(hypothesis, limit=3, pico=pico)
        
        print(f"  Results Found: {len(results)}")
        for paper, relevance, path in results:
            rel_status = "RELEVANT" if relevance.is_relevant else "NOT RELEVANT"
            print(f"    - [{rel_status}] {paper.title[:60]}...")
            if relevance.is_relevant:
                print(f"      Reason: {relevance.reason}")
        
        print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    stress_test()