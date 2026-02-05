import unittest
from pathlib import Path
from synthai.backend.app.services.schema.registry_manager import RegistryManager

class TestRegistryManager(unittest.TestCase):
    def setUp(self):
        # Use a dummy config path
        self.rm = RegistryManager(registry_path=Path("dummy.json"))
        self.rm.mappings = {"C123": "KNOWN_VAR"}

    def test_get_canonical_known(self):
        name = self.rm.get_canonical_name("C123", "Some Variable")
        self.assertEqual(name, "KNOWN_VAR")

    def test_get_canonical_unknown(self):
        name = self.rm.get_canonical_name("C999", "New Variable")
        self.assertEqual(name, "VAR_C999_NEW_VARIABLE")

    def test_slugify(self):
        slug = self.rm._slugify("Complex-Variable (Test)")
        self.assertEqual(slug, "COMPLEX_VARIABLE_TEST")

if __name__ == '__main__':
    unittest.main()
