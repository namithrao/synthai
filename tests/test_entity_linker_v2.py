import pytest
from synthai.backend.app.services.extraction.entity_linker import EntityLinker

def test_entity_linker_resolution():
    # Note: This test will attempt to download the UMLS KB (~1GB) if not present.
    # In a real environment, we would pre-install this.
    linker = EntityLinker(model_name="en_core_sci_sm") # Use small for test
    
    # Test normalization
    res1 = linker.link("BP")
    print(f"BP Linked to: {res1['canonical_name']} (CUI: {res1['cui']})")
    assert "blood pressure" in res1['canonical_name'].lower()
    
    res2 = linker.link("Blood Pressure")
    assert res1['cui'] == res2['cui'] # They should resolve to the same UMLS CUI
