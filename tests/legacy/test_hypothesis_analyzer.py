import os
import json
import pytest
from unittest.mock import patch, MagicMock
from synthai.hypothesis_analyzer.hypothesis_analyzer import analyze_hypothesis

@patch.dict(os.environ, {"GEMINI_API_KEY": "test_key"})
@patch('google.genai.Client')
def test_analyze_hypothesis(mock_genai_client):
    # Mock response for a PICO extraction
    mock_response_dict = {
        "population": "patients with distal femur fractures",
        "intervention": "dual plating",
        "comparison": "lateral plating",
        "outcome": "time to weight bearing"
    }
    
    mock_response = MagicMock()
    mock_response.text = json.dumps(mock_response_dict)
    
    mock_client_instance = mock_genai_client.return_value
    mock_client_instance.models.generate_content.return_value = mock_response
    
    hypothesis = "In patients with distal femur fractures, does dual plating lead to faster time to weight bearing compared to lateral plating?"
    result = analyze_hypothesis(hypothesis)
    
    assert result["intervention"] == "dual plating"
    assert result["outcome"] == "time to weight bearing"
