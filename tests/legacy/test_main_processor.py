import pytest
from unittest.mock import patch, MagicMock, call
import os
from pathlib import Path
from synthai.main_processor.main import process_papers
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

@pytest.fixture
def papers_dir(tmp_path):
    papers_path = tmp_path / "papers"
    papers_path.mkdir()
    
    # Create a dummy PDF file with two pages
    pdf_path = papers_path / "paper1.pdf"
    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    # Page 1: A relevant section
    c.drawString(100, 750, "Abstract: Aspirin prevents heart attacks.")
    c.showPage()
    # Page 2: An irrelevant section
    c.drawString(100, 750, "This is the bibliography.")
    c.save()
    
    return str(papers_path)

@patch('synthai.main_processor.main.EntityLinker')
@patch('synthai.main_processor.main.extract_text_from_pdf')
@patch('synthai.main_processor.main.extract_entities_and_relationships')
@patch('synthai.main_processor.main.GraphManager')
def test_process_papers(mock_graph_manager, mock_entity_extractor, mock_pdf_extractor, mock_entity_linker_cls, papers_dir):
    # Mock the return values of the external services
    mock_pdf_extractor.return_value = [
        "Abstract: Aspirin prevents heart attacks.",
        "This is the bibliography."
    ]
    mock_entity_extractor.return_value = {
        "entities": [
            {"name": "Aspirin", "type": "Drug"},
            {"name": "heart attacks", "type": "Condition"}
        ],
        "relationships": [
            {"source": "Aspirin", "target": "heart attacks", "type": "prevents"}
        ]
    }
    
    # Mock Entity Linker to return NO matches (passthrough behavior)
    mock_linker_instance = mock_entity_linker_cls.return_value
    mock_linker_instance.link_entities.return_value = []
    
    # Get the mock instance of the GraphManager
    mock_gm_instance = mock_graph_manager.return_value
    
    # Call the main processing function
    process_papers(papers_dir)
    
    # Assert that the PDF extractor was called
    mock_pdf_extractor.assert_called_once()
    
    # Assert that the entity extractor was called only for the relevant page
    mock_entity_extractor.assert_called_once_with("Abstract: Aspirin prevents heart attacks.")
    
    # Assert that the graph manager was used correctly
    # Since linking failed (empty list), names should be original and cui should be None
    mock_gm_instance.add_node.assert_any_call(
        "Aspirin", 
        type="Drug", 
        cui=None,
        variable_type=None,
        statistical_metadata=None
    )
    mock_gm_instance.add_node.assert_any_call(
        "heart attacks", 
        type="Condition", 
        cui=None,
        variable_type=None,
        statistical_metadata=None
    )
    mock_gm_instance.add_edge.assert_called_once_with("Aspirin", "heart attacks", type="prevents")


@patch('synthai.main_processor.main.EntityLinker')
@patch('synthai.main_processor.main.extract_text_from_pdf')
@patch('synthai.main_processor.main.extract_entities_and_relationships')
@patch('synthai.main_processor.main.GraphManager')
def test_process_papers_with_entity_linking(mock_graph_manager, mock_entity_extractor, mock_pdf_extractor, mock_entity_linker_cls, papers_dir):
    """
    Test that entities are normalized before being added to the graph.
    """
    # Mock PDF content
    mock_pdf_extractor.return_value = ["Abstract: Aspirin prevents heart attacks."]
    
    # Mock LLM extraction
    mock_entity_extractor.return_value = {
        "entities": [
            {
                "name": "Aspirin", 
                "type": "Drug",
                "variable_type": "Binary",
                "statistical_metadata": None
            },
            {
                "name": "heart attacks", 
                "type": "Condition",
                "variable_type": "Binary",
                "statistical_metadata": {"risk_reduction": "20%"}
            }
        ],
        "relationships": [
            {"source": "Aspirin", "target": "heart attacks", "type": "prevents"}
        ]
    }
    
    # Mock Entity Linker behavior
    mock_linker_instance = mock_entity_linker_cls.return_value
    
    def link_side_effect(text):
        if text.lower() == "heart attacks":
            return [{
                "canonical_name": "Myocardial Infarction",
                "cui": "C0027051",
                "score": 0.9,
                "definition": "Heart attack definition"
            }]
        elif text.lower() == "aspirin":
             return [{
                "canonical_name": "Aspirin",
                "cui": "C0004057",
                "score": 0.99,
                "definition": "Aspirin definition"
            }]
        return []
    
    mock_linker_instance.link_entities.side_effect = link_side_effect
    
    # Run
    process_papers(papers_dir)
    
    mock_gm = mock_graph_manager.return_value
    
    # Verify Nodes were added with Normalized Names AND Metadata
    mock_gm.add_node.assert_any_call(
        "Aspirin", 
        type="Drug", 
        cui="C0004057",
        variable_type="Binary",
        statistical_metadata=None
    )
    mock_gm.add_node.assert_any_call(
        "Myocardial Infarction", 
        type="Condition", 
        cui="C0027051",
        variable_type="Binary",
        statistical_metadata={"risk_reduction": "20%"}
    )
    
    # Verify Edge uses Normalized Names
    mock_gm.add_edge.assert_called_once_with("Aspirin", "Myocardial Infarction", type="prevents")