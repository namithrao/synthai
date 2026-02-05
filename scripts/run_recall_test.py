import os
import sys
from typing import List

# Ensure backend is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from synthai.backend.services.discovery.discovery_service import DiscoveryService

def run_recall_test():
    hypothesis = "In patients with distal femur fractures, does a dual plate approach or a lateral plate approach lead to faster time to weight bearing?"
    
    # Gold standard PMCIDs (Approximate for the distal femur papers)
    # testPaper2: 4333633 (PMC)
    # testPaper3: 6516058 (PMC)
    # testPaper5: 8467472 (PMC)
    # testPaper8: 9111816 (PMC)
    # testPaper9: 7752003 (PMC)
    gold_standard_pmcids = {"4333633", "6516058", "8467472", "9111816", "7752003"}
    
    print(f"Starting Recall Test for Hypothesis: {hypothesis}\n")
    
    discovery = DiscoveryService()
    results = discovery.run_discovery(hypothesis, limit=20)
    
    found_pmcids = {res[0].pmcid for res in results if res[0].pmcid}
    
    print(f"Found {len(found_pmcids)} PMCIDs in search results.")
    
    matches = gold_standard_pmcids.intersection(found_pmcids)
    recall = len(matches) / len(gold_standard_pmcids)
    
    print(f"\n--- Recall Results ---")
    print(f"Gold Standard IDs: {gold_standard_pmcids}")
    print(f"Matched IDs: {matches}")
    print(f"Recall: {recall * 100:.2f}%")
    
    if recall > 0.5:
        print("\nSUCCESS: Recall test passed (>50% recovery).")
    else:
        print("\nFAILURE: Recall test failed (<50% recovery). Consider tuning query generation.")

if __name__ == "__main__":
    run_recall_test()