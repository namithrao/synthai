import pytest
import os
from pathlib import Path
from synthai.backend.app.services.extraction.visual_extractor import extract_assets

# Assume we run from project root
PAPER_PATH = "papers/testPaper1.pdf"
OUTPUT_DIR = "temp_batches/test_assets"

def test_extract_assets():
    if not os.path.exists(PAPER_PATH):
        pytest.skip(f"Paper not found: {PAPER_PATH}")
        
    assets = extract_assets(PAPER_PATH, OUTPUT_DIR)
    
    assert isinstance(assets, list)
    for asset in assets:
        assert asset.paper_id == "testPaper1"
        assert asset.asset_type in ["Table", "Figure"]
        assert os.path.exists(asset.image_path)
        assert asset.page_number > 0

    print(f"\nExtracted {len(assets)} assets from {PAPER_PATH}")

if __name__ == "__main__":
    test_extract_assets()