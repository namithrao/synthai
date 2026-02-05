import pytest
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
from synthai.backend.services.extraction.asset_manager import AssetManager
from synthai.backend.schemas import ExtractedAsset

@pytest.fixture
def asset_manager(tmp_path):
    raw_dir = tmp_path / "raw"
    out_dir = tmp_path / "out"
    raw_dir.mkdir()
    out_dir.mkdir()
    return AssetManager(raw_data_dir=str(raw_dir), output_dir=str(out_dir))

def test_get_assets_xml(asset_manager):
    paper_id = "PMC123"
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
    <article>
        <body>
            <table-wrap id="T1">
                <caption><p>Test Table</p></caption>
                <table><tr><td>Data</td></tr></table>
            </table-wrap>
        </body>
    </article>
    """
    xml_path = Path(asset_manager.raw_data_dir) / f"{paper_id}.xml"
    xml_path.write_text(xml_content)
    
    assets = asset_manager.get_assets(paper_id)
    
    assert len(assets) == 1
    assert assets[0].asset_type == "Table"
    assert assets[0].caption == "Test Table"
    assert assets[0].text_content is not None

@patch("synthai.backend.services.extraction.asset_manager.pdf_extract_assets")
def test_get_assets_pdf_fallback(mock_pdf_extract, asset_manager):
    paper_id = "test_paper"
    pdf_path = Path(asset_manager.raw_data_dir) / f"{paper_id}.pdf"
    pdf_path.touch() # Create dummy file
    
    mock_pdf_extract.return_value = [
        ExtractedAsset(paper_id=paper_id, asset_type="Figure", image_path="fig.png")
    ]
    
    assets = asset_manager.get_assets(paper_id)
    
    assert len(assets) == 1
    assert assets[0].asset_type == "Figure"
    mock_pdf_extract.assert_called_once()
