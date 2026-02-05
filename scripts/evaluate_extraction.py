import os
import sys
import json
from pathlib import Path
from typing import Set

# Ensure backend is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from synthai.backend.services.extraction.extraction_service import ExtractionService
from synthai.backend.schemas import PICO

def evaluate():
    print("--- Extraction Evaluation (Doctor's Test) ---")
    
    # 1. Load Gold Standard CUIs
    gold_path = Path("metadata/gold_standard_variables.json")
    with open(gold_path, "r") as f:
        gold_data = json.load(f)
    
    gold_cuis = {item.get("metadata", {}).get("CUI") for item in gold_data if item.get("metadata") and item.get("metadata", {}).get("CUI")}
    gold_names = {item.get("name").lower() for item in gold_data if item.get("name")}
    
    print(f"Loaded {len(gold_cuis)} unique CUIs and {len(gold_names)} names from Gold Standard.")

    # 2. Target Papers (using local filenames from papers/ folder)
    target_papers = ["testPaper5"]
    
    # 3. Setup PICO context
    pico = PICO(
        population="distal femur fractures",
        intervention="dual plate approach",
        comparison="lateral plate approach",
        outcome="time to weight bearing"
    )
    
    # 4. Run Extraction
    service = ExtractionService()
    
    found_cuis = set()
    found_names = set()
    
    for paper_id in target_papers:
        try:
            service.process_paper(paper_id, pico=pico)
        except Exception as e:
            print(f"Error processing {paper_id}: {e}")
            
    # 5. Collect Results
    extracted_vars = service.get_extracted_variables()
    for v in extracted_vars:
        found_cuis.add(v["id"])
        found_names.add(v["name"].lower())
        
    # 6. Calculate Metrics
    cui_matches = gold_cuis.intersection(found_cuis)
    name_matches = gold_names.intersection(found_names)
    
    recall_cui = len(cui_matches) / len(gold_cuis) if gold_cuis else 0
    recall_name = len(name_matches) / len(gold_names) if gold_names else 0
    
    print("\n--- Results ---")
    print(f"Extracted Variables Count: {len(extracted_vars)}")
    print(f"CUI Matches: {len(cui_matches)} / {len(gold_cuis)} (Recall: {recall_cui*100:.2f}%)")
    print(f"Name Matches: {len(name_matches)} / {len(gold_names)} (Recall: {recall_name*100:.2f}%)")
    
    if recall_name > 0.1 or recall_cui > 0.1: 
        print("\nSUCCESS: Extraction pipeline verified on local PDFs.")
    else:
        print("\nFAILURE: Extraction recall below threshold. Check if PDF extraction is working.")

if __name__ == "__main__":
    evaluate()