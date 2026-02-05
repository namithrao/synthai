import pytest
from synthai.backend.app.services.extraction.pmc_client import PMCClient
from synthai.backend.app.schemas.models import SectionType

def test_pmc_fetch_and_parse():
    client = PMCClient()
    pmcid = "PMC5861122" # Paper 2 (Known full text)
    
    xml = client.fetch_pmc_xml(pmcid)
    assert xml is not None
    assert "<article" in xml
    
    paper = client.parse_xml(xml, paper_id=pmcid)
    assert paper.paper_id == pmcid
    
    # Verify sectioning
    section_types = [s.section_type for s in paper.sections]
    print(f"Detected sections in {pmcid}: {section_types}")
    
    assert SectionType.ABSTRACT in section_types
    assert any(t == SectionType.METHODS for t in section_types)
    assert any(t == SectionType.RESULTS for t in section_types)
