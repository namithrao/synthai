
import os
import sys
import json
import csv
from pathlib import Path
from tqdm import tqdm

# Add project root
project_root = Path(__file__).resolve().parents[3]
if str(project_root) not in sys.path:
    sys.path.append(str(project_root))

from synthai.backend.app.services.extraction.visual_extractor import extract_assets
from synthai.backend.app.services.extraction.pdf_extractor import extract_sections_from_pdf
from synthai.backend.app.services.extraction.medgemma_extractor import MedGemmaExtractor
from synthai.backend.app.services.extraction.semantic_validator import SemanticValidator
from synthai.backend.app.services.graph.graph_manager import GraphManager
from synthai.backend.app.schemas.models import Entity, SectionType

PAPERS_DIR = project_root / "papers"
ASSETS_DIR = project_root / "temp_batches/assets"
REPORTS_DIR = project_root / "reports"
OUTPUT_GRAPH = project_root / "knowledge_graph.graphml"

def process_result(res, paper_id, source, asset_type, validator, graph_manager, verification_rows, traceability_log):
    # C. Semantic Validation
    val_result = validator.validate(res.variable_name)
    
    if val_result.is_valid:
        # D. Graph Update
        node_id = val_result.cui if val_result.cui else res.variable_name
        
        evidence = {
            "value": res.value,
            "unit": res.unit,
            "cohort": res.cohort_group,
            "p_value": res.p_value,
            "source_paper": paper_id,
            "source_asset": source,
            "asset_type": asset_type,
            "tui": val_result.tui,
            "attributes": res.attributes
        }
        
        # Update Graph
        entity = Entity(
            id=node_id,
            entity_type="Variable",
            aliases=[res.variable_name, val_result.standardized_name],
            metadata={"tui": val_result.tui}
        )
        graph_manager.upsert_entity(entity)
        graph_manager.add_variable_evidence(node_id, evidence)
        
        # Add Relationship Evidence
        for rel_text in res.relationships:
            graph_manager.add_relationship_evidence(
                node_id, 
                rel_text, 
                {"source_paper": paper_id, "source_asset": source}
            )
        
        # Log for Report
        verification_rows.append({
            "paper_id": paper_id,
            "extracted_variable": res.variable_name,
            "standardized_variable": val_result.standardized_name,
            "value": res.value,
            "unit": res.unit,
            "source_table": Path(source).name if asset_type != "text" else "Results Text",
            "cui": val_result.cui,
            "attributes": json.dumps(res.attributes),
            "relationships": json.dumps(res.relationships)
        })
        
        # Traceability
        if node_id not in traceability_log:
            traceability_log[node_id] = []
        traceability_log[node_id].append(evidence)

def run_pipeline():
    print("Initializing Pipeline Components...")
    
    # 1. Initialize Components
    try:
        extractor = MedGemmaExtractor()
    except Exception as e:
        print(f"CRITICAL: Failed to load MedGemma: {e}")
        return

    validator = SemanticValidator()
    graph_manager = GraphManager()
    
    # Prepare Reporting
    traceability_log = {}
    verification_rows = []
    
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # 2. Iterate Papers
    pdf_files = list(PAPERS_DIR.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDFs found in {PAPERS_DIR}")
        return

    print(f"Processing {len(pdf_files)} papers...")
    
    # Filter out specific papers to speed up processing
    allowed_papers = {"testPaper2", "testPaper3", "testPaper5", "testPaper8", "testPaper9"}
    
    for pdf_path in tqdm(pdf_files, desc="Papers"):
        paper_id = pdf_path.stem
        
        if paper_id not in allowed_papers:
            continue
            
        paper_extracted_count = 0
        
        # A. Visual Asset Extraction
        assets = extract_assets(str(pdf_path), str(ASSETS_DIR))
        
        for asset in assets:
            # B. MedGemma Extraction
            results = extractor.extract(asset.image_path, asset.caption)
            paper_extracted_count += len(results)
            
            for res in results:
                process_result(res, paper_id, asset.image_path, asset.asset_type, 
                             validator, graph_manager, verification_rows, traceability_log)

        # Fallback: Text Extraction if low yield (arbitrary threshold < 3 variables)
        if paper_extracted_count < 3:
            print(f"Low visual yield for {paper_id} ({paper_extracted_count} vars). Attempting text extraction...")
            sectioned_paper = extract_sections_from_pdf(str(pdf_path), paper_id)
            
            for section in sectioned_paper.sections:
                if section.section_type == SectionType.RESULTS:
                    print(f"Found Results section in {paper_id}. Extracting...")
                    text_results = extractor.extract_from_text(section.content[:4000]) # Limit context window
                    
                    for res in text_results:
                        process_result(res, paper_id, "Results Section", "text", 
                                     validator, graph_manager, verification_rows, traceability_log)

    # 3. Finalize & Save
    print("Saving outputs...")
    
    # Save Graph
    g = graph_manager.to_graphml_compatible()
    import networkx as nx
    nx.write_graphml(g, str(OUTPUT_GRAPH))
    print(f"Graph saved to {OUTPUT_GRAPH}")
    
    # Save Report
    with open(REPORTS_DIR / "extraction_verification.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["paper_id", "extracted_variable", "standardized_variable", "value", "unit", "source_table", "cui", "attributes", "relationships"])
        writer.writeheader()
        writer.writerows(verification_rows)
    print(f"Report saved to {REPORTS_DIR / 'extraction_verification.csv'}")
    
    # Save Traceability
    with open(REPORTS_DIR / "traceability_log.json", "w") as f:
        json.dump(traceability_log, f, indent=2)

if __name__ == "__main__":
    run_pipeline()
