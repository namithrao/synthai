import pytest
from unittest.mock import patch, MagicMock
from synthai.backend.services.extraction.umls_client import UmlsClient

@pytest.fixture
def umls_client():
    return UmlsClient(api_key="fake-key")

@patch("requests.get")
def test_get_preferred_label(mock_get, umls_client):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "result": {
            "name": "Diabetes Mellitus"
        }
    }
    mock_get.return_value = mock_resp
    
    label = umls_client.get_preferred_label("C0011849")
    assert label == "Diabetes Mellitus"
    mock_get.assert_called_once()

@patch("requests.get")
def test_get_semantic_types(mock_get, umls_client):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "result": {
            "semanticTypes": [
                {"name": "Disease or Syndrome"}
            ]
        }
    }
    mock_get.return_value = mock_resp
    
    types = umls_client.get_semantic_types("C0011849")
    assert "Disease or Syndrome" in types
