import os
from pathlib import Path
from typing import List
from synthai.backend.schemas import ExtractedAsset
from synthai.backend.services.extraction.jats_parser import JatsParser
from synthai.backend.app.services.extraction.visual_extractor import extract_assets as pdf_extract_assets

class AssetManager:
    """
    Coordinates extraction of assets from papers.
    Optimized: Only extracts Tables to improve speed.
    """
    
    def __init__(self, raw_data_dir: str = "synthai/data/raw_papers/", output_dir: str = "temp_assets/"):
        self.raw_data_dir = Path(raw_data_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def get_assets(self, paper_id: str) -> List[ExtractedAsset]:
        """
        Extracts Table assets for a given paper.
        Tries XML first, then PDF.
        """
        # 1. Try XML
        xml_path = self.raw_data_dir / f"{paper_id}.xml"
        if xml_path.exists():
            print(f"  [AssetManager] Found XML for {paper_id}. Using JATS parser.")
            with open(xml_path, "r", encoding="utf-8") as f:
                xml_content = f.read()
            
            parser = JatsParser(xml_content, paper_id)
            
            # ONLY extract tables
            tables = parser.extract_tables()
            
            assets = []
            for t in tables:
                assets.append(ExtractedAsset(
                    paper_id=t.paper_id,
                    asset_type="Table",
                    text_content=t.text_content,
                    caption=t.caption,
                    image_path="" 
                ))
                
            if assets:
                return assets

        # 2. Fallback to PDF
        pdf_path = self.raw_data_dir / f"{paper_id}.pdf"
        if not pdf_path.exists():
            pdf_path = Path("papers") / f"{paper_id}.pdf"
            
        if pdf_path.exists():
            print(f"  [AssetManager] Using PDF fallback for {paper_id}.")
            all_assets = pdf_extract_assets(str(pdf_path), str(self.output_dir))
            # FILTER: Only keep tables
            return [a for a in all_assets if a.asset_type == "Table"]
            
        print(f"  [AssetManager] WARNING: No source found for {paper_id}.")
        return []