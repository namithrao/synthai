import os
import json
import pytest
from unittest.mock import patch, MagicMock
from .entity_extractor import extract_entities_and_relationships

@patch.dict(os.environ, {"GEMINI_API_KEY": "test_key"})
@patch('google.genai.Client')
def test_extract_entities_and_relationships(mock_genai_client):
    # Mock the LLM response
    mock_response_dict = {
        "entities": [
            {"name": "Aspirin", "type": "Drug"},
            {"name": "heart attack", "type": "Condition"}
        ],
        "relationships": [
            {"source": "Aspirin", "target": "heart attack", "type": "prevents"}
        ]
    }
    
    # The `generate_content` method returns a response object with a `text` attribute.
    mock_response = MagicMock()
    mock_response.text = json.dumps(mock_response_dict)

    # The mock for the Client class needs to return an object that has a `models` attribute.
    # The `models` attribute needs to have a `generate_content` method.
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.generate_content.return_value = mock_response

    sample_text = "Aspirin is used to prevent heart attack."
    
    result = extract_entities_and_relationships(sample_text)
    
    assert result is not None
    assert "entities" in result
    assert "relationships" in result
    assert len(result["entities"]) == 2
    assert len(result["relationships"]) == 1
    assert result["entities"][0]["name"] == "Aspirin"
    assert result["relationships"][0]["type"] == "prevents"

@patch.dict(os.environ, {"GEMINI_API_KEY": "test_key"})
@patch('google.genai.Client')
def test_extract_entities_with_metadata(mock_genai_client):
    """
    Test that the extractor parses rich metadata from the LLM response.
    """
    mock_response_dict = {
        "entities": [
            {
                "name": "Systolic Blood Pressure", 
                "type": "Biomarker",
                "variable_type": "Continuous",
                "statistical_metadata": {
                    "mean": 120,
                    "sd": 15,
                    "unit": "mmHg",
                    "distribution": "Normal"
                }
            }
        ],
        "relationships": []
    }
    
    mock_response = MagicMock()
    mock_response.text = json.dumps(mock_response_dict)
    
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.generate_content.return_value = mock_response
    
    sample_text = "Mean SBP was 120 (SD 15)."
    result = extract_entities_and_relationships(sample_text)
    
    assert result["entities"][0]["variable_type"] == "Continuous"
    assert result["entities"][0]["statistical_metadata"]["mean"] == 120