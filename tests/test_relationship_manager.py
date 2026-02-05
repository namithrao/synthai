import unittest
from unittest.mock import MagicMock
from synthai.backend.app.services.extraction.relationship_manager import RelationshipManager
from synthai.backend.app.services.extraction.semantic_validator import ValidationResult

class TestRelationshipManager(unittest.TestCase):
    def setUp(self):
        self.mock_validator = MagicMock()
        self.rm = RelationshipManager(self.mock_validator)

    def test_extract_claims(self):
        # Setup Mock NLP
        mock_doc = MagicMock()
        mock_ent = MagicMock()
        mock_ent.text = "mortality"
        mock_doc.ents = [mock_ent]
        
        self.mock_validator.nlp.return_value = mock_doc
        
        # Setup Mock Validate
        self.mock_validator.validate.return_value = ValidationResult(
            is_valid=True,
            cui="C0026565",
            standardized_name="Mortality",
            reason="Allowed"
        )
        
        # Test
        claims = self.rm.extract_claims("Age", "Associated with higher mortality")
        
        self.assertEqual(len(claims), 1)
        self.assertEqual(claims[0]['target_cui'], "C0026565")
        self.assertEqual(claims[0]['target_name'], "Mortality")
        
        # Verify call
        self.mock_validator.validate.assert_called_with("mortality")

    def test_avoid_self_loop(self):
        # Setup Mock NLP
        mock_doc = MagicMock()
        mock_ent = MagicMock()
        mock_ent.text = "Age"
        mock_doc.ents = [mock_ent]
        
        self.mock_validator.nlp.return_value = mock_doc
        self.mock_validator.validate.return_value = ValidationResult(is_valid=True, cui="C123", standardized_name="Age")
        
        claims = self.rm.extract_claims("Age", "Correlation with Age")
        self.assertEqual(len(claims), 0)

if __name__ == '__main__':
    unittest.main()
