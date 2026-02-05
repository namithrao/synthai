import unittest
from unittest.mock import MagicMock, patch
import json
from synthai.backend.app.services.extraction.medgemma_extractor import MedGemmaExtractor

class TestMedGemmaTextExtraction(unittest.TestCase):

    @patch('synthai.backend.app.services.extraction.medgemma_extractor.AutoProcessor')
    @patch('synthai.backend.app.services.extraction.medgemma_extractor.AutoModelForImageTextToText')
    def setUp(self, mock_model, mock_processor):
        # Initialize without loading real weights
        self.extractor = MedGemmaExtractor(model_path="dummy/path")
        # Mock _run_inference to avoid calling the model
        self.extractor._run_inference = MagicMock()

    def test_extract_table_text(self):
        # Setup mock return
        self.extractor._run_inference.return_value = [
            type('obj', (object,), {
                'variable_name': 'Age',
                'value': '65.5',
                'unit': 'years',
                'cohort_group': 'Total',
                'p_value': None,
                'attributes': {'sd': 12.3},
                'relationships': []
            })
        ]
        
        # Call method
        text = "Age | 65.5 (12.3)"
        caption = "Table 1: Demographics"
        self.extractor.extract_table_text(text, caption)
        
        # Verify call arguments
        args, _ = self.extractor._run_inference.call_args
        conversation = args[0]
        # Check if the text is present (allowing for formatting differences)
        self.assertIn("Age | 65.5 (12.3)", conversation[0]['content'][0]['text'])

    def test_extract_from_text(self):
        # Call method
        text = "The mean BMI was 25.4."
        self.extractor.extract_from_text(text)
        
        # Verify call arguments
        args, _ = self.extractor._run_inference.call_args
        conversation = args[0]
        self.assertIn("The mean BMI was 25.4.", conversation[0]['content'][0]['text'])

if __name__ == '__main__':
    unittest.main()