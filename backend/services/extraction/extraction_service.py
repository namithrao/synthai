from typing import List, Optional
from pathlib import Path
import re
from synthai.backend.schemas import ExtractedAsset, ExtractionResult, PICO, Claim, SectionType
from synthai.backend.services.extraction.asset_manager import AssetManager
from synthai.backend.services.extraction.medgemma_extractor import MedGemmaExtractor
from synthai.backend.services.extraction.fast_table_extractor import FastTableExtractor
from synthai.backend.services.extraction.semantic_validator import SemanticValidator
from synthai.backend.services.extraction.hierarchy_manager import HierarchyManager
from synthai.backend.services.extraction.relationship_manager import RelationshipManager
from synthai.backend.services.graph.graph_manager import GraphManager
from synthai.backend.services.discovery.pico_decomposer import PICODecomposer

class ExtractionService:
    """
    Orchestrates the full extraction pipeline for medical papers.
    """
    
    PRIORITY_KEYWORDS = ["characteristic", "demographic", "outcome", "result", "baseline", "comparison", "union", "healing", "weight"]

    def __init__(self, output_dir: str = "temp_assets/", graph_path: str = "knowledge_graph.graphml"):
        self.asset_manager = AssetManager(output_dir=output_dir)
        self.fast_extractor = FastTableExtractor()
        self.medgemma = None 
        self.validator = SemanticValidator()
        self.hierarchy_manager = HierarchyManager()
        self.relationship_manager = RelationshipManager(self.validator)
        self.graph_manager = GraphManager()
        self.graph_path = Path(graph_path)
        self.decomposer = PICODecomposer()

    def process_paper(self, paper_id: str, pico: Optional[PICO] = None):
        print(f"[ExtractionService] Processing paper: {paper_id}")
        
        assets = self.asset_manager.get_assets(paper_id)
        if not assets:
            return

        scored_assets = []
        for a in assets:
            score = 0
            if "1" in a.caption or "2" in a.caption: score += 5
            if any(k.lower() in a.caption.lower() for k in self.PRIORITY_KEYWORDS):
                score += 10
            scored_assets.append((score, a))
        
        scored_assets.sort(key=lambda x: x[0], reverse=True)
        top_assets = [x[1] for x in scored_assets[:3]]
        
        for asset in top_assets:
            print(f"  Analyzing Table: {asset.caption[:50]}...")
            
            raw_results = []
            if asset.text_content:
                raw_results = self.fast_extractor.extract(asset.text_content, asset.caption, pico)
            else:
                if self.medgemma is None:
                    self.medgemma = MedGemmaExtractor()
                raw_results = self.medgemma.extract(asset.image_path, asset.caption, pico)
            
            results = self.hierarchy_manager.normalize(raw_results, asset.text_content or "")
            
            for res in results:
                val_res = self.validator.validate(res.variable_name)
                
                # REFINEMENT: If UMLS fails, use AI normalization to ensure merging
                if val_res.is_valid and val_res.cui:
                    node_id = val_res.cui
                    preferred_name = val_res.preferred_name
                else:
                    # Map "Time to bone union" -> "bone_union_time"
                    norm_slug = self.decomposer.normalize_variable_name(res.variable_name)
                    node_id = f"norm:{norm_slug}"
                    preferred_name = res.variable_name
                
                evidence = {
                    "source_paper": paper_id,
                    "preferred_name": preferred_name,
                    "value": str(res.value) if res.value is not None else "",
                    "unit": res.unit,
                    "cohort": str(res.cohort_group) if res.cohort_group is not None else "",
                    "attributes": res.attributes
                }
                self.graph_manager.add_variable_evidence(node_id, evidence)
            
            print(f"  Extracted {len(results)} variables from this table.")

    def save_graph(self):
        import networkx as nx
        g_out = self.graph_manager.to_graphml_compatible()
        nx.write_graphml(g_out, str(self.graph_path))
        
    def get_extracted_variables(self) -> List[dict]:
        vars_list = []
        for node, data in self.graph_manager.graph.nodes(data=True):
            evidence = data.get('evidence', [])
            if evidence:
                # Take the preferred name from evidence, but strip [Unverified] if it's there
                # and use a clean display name
                display_name = evidence[-1].get('preferred_name', node)
                
                vars_list.append({
                    "id": node,
                    "name": display_name,
                    "evidence_count": len(evidence),
                    "latest_value": evidence[-1].get('value'),
                    "unit": evidence[-1].get('unit')
                })
        return vars_list