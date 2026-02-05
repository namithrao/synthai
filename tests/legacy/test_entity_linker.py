import pytest
from .entity_linker import EntityLinker

def test_link_entity():
    """
    Tests that the EntityLinker can correctly identify and link a medical term.
    Note: This test will be slow on the first run as it may download the UMLS knowledge base.
    """
    linker = EntityLinker()
    text = "The patient had a heart attack."
    linked_entities = linker.link_entities(text)
    
    assert len(linked_entities) > 0
    
    # Check if 'heart attack' was linked to 'Myocardial Infarction'
    found = False
    for entity in linked_entities:
        # C0027051 is the CUI for Myocardial Infarction
        if entity['cui'] == 'C0027051':
            found = True
            assert entity['text'].lower() == 'heart attack'
            assert entity['canonical_name'].lower() == 'myocardial infarction'
            assert entity['score'] > 0.9 # Should be a confident match
            break
            
    assert found, "Could not link 'heart attack' to CUI C0027051"