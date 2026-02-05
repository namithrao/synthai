import unittest
from synthai.backend.app.schemas.models import ExtractionResult
from synthai.backend.app.services.extraction.hierarchy_manager import HierarchyManager

class TestHierarchyManager(unittest.TestCase):
    def setUp(self):
        self.hm = HierarchyManager()

    def test_indentation_grouping(self):
        raw_text = """
Age
  ≤30       8 (16.7%)
  31–40     4 (8.3%)
Gender
  Male      10 (20%)
        """
        results = [
            ExtractionResult(variable_name="Age", value="", unit=""),
            ExtractionResult(variable_name="≤30", value="8 (16.7%)", unit=""),
            ExtractionResult(variable_name="31–40", value="4 (8.3%)", unit=""),
            ExtractionResult(variable_name="Gender", value="", unit=""),
            ExtractionResult(variable_name="Male", value="10 (20%)", unit="")
        ]

        normalized = self.hm.normalize(results, raw_text)

        # Check Age Children
        self.assertEqual(normalized[1].variable_name, "Age")
        self.assertEqual(normalized[1].attributes.get("category"), "≤30")
        
        self.assertEqual(normalized[2].variable_name, "Age")
        self.assertEqual(normalized[2].attributes.get("category"), "31–40")

        # Check Gender Child
        self.assertEqual(normalized[4].variable_name, "Gender")
        self.assertEqual(normalized[4].attributes.get("category"), "Male")

        # Check Parents remain top level
        self.assertEqual(normalized[0].variable_name, "Age")
        self.assertIsNone(normalized[0].attributes.get("category"))

    def test_datatype_grouping_without_text(self):
        # Even without raw text, should guess based on type/name
        results = [
            ExtractionResult(variable_name="Age", value="", unit=""),
            ExtractionResult(variable_name="≤30", value="8 (16.7%)", unit=""), # Looks like category value & name
        ]

        normalized = self.hm.normalize(results, raw_text="")
        
        self.assertEqual(normalized[1].variable_name, "Age")
        self.assertEqual(normalized[1].attributes.get("category"), "≤30")

if __name__ == '__main__':
    unittest.main()
