import pytest
from unittest.mock import patch, MagicMock
from synthai.backend.services.extraction.semantic_validator import SemanticValidator, ValidationResult

@pytest.fixture
def mock_validator():
    with patch("spacy.load") as mock_spacy:
        # Mock NLP doc
        mock_nlp = MagicMock()
        mock_spacy.return_value = mock_nlp
        
        # Mock Linker
        mock_linker = MagicMock()
        mock_nlp.get_pipe.return_value = mock_linker
        
        # Mock Config loading
        mock_config = {
            "allowed_roots": ["T032"], # Organism Attribute (Age)
            "blocked_roots": ["T062"], # Research Activity
            "conditional_roots": {}
        }
        
        with patch("yaml.safe_load", return_value=mock_config):
            with patch("builtins.open", MagicMock()):
                validator = SemanticValidator(config_path="fake_path")
                # Attach mocks for manual control
                validator.mock_nlp = mock_nlp
                validator.mock_linker = mock_linker
                return validator

def test_validate_valid_entity(mock_validator):
    # Setup mock entity
    mock_ent = MagicMock()
    mock_ent._.kb_ents = [("C0001779", 1.0)]
    mock_validator.mock_nlp.return_value.ents = [mock_ent]
    
    # Setup mock umls entity in KB
    mock_umls_ent = MagicMock()
    mock_umls_ent.types = ["T032"]
    mock_umls_ent.canonical_name = "Age"
    mock_validator.mock_linker.kb.cui_to_entity = {"C0001779": mock_umls_ent}
    
    # Mock UMLS Client
    with patch.object(mock_validator.umls_client, "get_preferred_label", return_value="Age (Preferred)"):
        result = mock_validator.validate("Patient Age")
        
        assert result.is_valid is True
        assert result.cui == "C0001779"
        assert result.preferred_name == "Age (Preferred)"
        assert result.tui == "T032"

def test_validate_blocked_entity(mock_validator):
    # Setup mock entity
    mock_ent = MagicMock()
    mock_ent._.kb_ents = [("C0038351", 1.0)]
    mock_validator.mock_nlp.return_value.ents = [mock_ent]
    
    # Setup mock umls entity in KB (Research Activity)
    mock_umls_ent = MagicMock()
    mock_umls_ent.types = ["T062"]
    mock_validator.mock_linker.kb.cui_to_entity = {"C0038351": mock_umls_ent}
    
    result = mock_validator.validate("Statistical Analysis")
    assert result.is_valid is False
    assert "explicitly blocked" in result.reason
