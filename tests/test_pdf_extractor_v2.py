import pytest
import os
from synthai.backend.app.services.extraction.pdf_extractor import extract_sections_from_pdf
from synthai.backend.app.schemas.models import SectionedPaper, SectionType

def test_extract_sections_from_pdf():
    # Use one of the test papers
    pdf_path = "papers/testPaper1.pdf"
    paper_id = "test_1"
    
    if not os.path.exists(pdf_path):
        pytest.skip(f"Test paper {pdf_path} not found.")
        
    result = extract_sections_from_pdf(pdf_path, paper_id)
    
    assert isinstance(result, SectionedPaper)
    assert result.paper_id == paper_id
    assert len(result.sections) > 0
    
    # Check if at least one section is found (even if it's 'OTHER' for now)
    assert any(s.section_type in SectionType for s in result.sections)

def test_section_filtering():
    # This will be used once filtering is implemented
    pdf_path = "papers/testPaper1.pdf"
    paper_id = "test_1"
    
    if not os.path.exists(pdf_path):
        pytest.skip(f"Test paper {pdf_path} not found.")
        
    result = extract_sections_from_pdf(pdf_path, paper_id)
    
    # We want to ensure we get specific high-signal sections
    found_types = [s.section_type for s in result.sections]
    found_headers = [(s.header, s.section_type) for s in result.sections]
    print(f"Found sections: {found_headers}")
    
    assert any(t in [SectionType.ABSTRACT, SectionType.METHODS, SectionType.RESULTS, SectionType.DISCUSSION] for t in found_types)

def test_no_noise_sections():
    pdf_path = "papers/testPaper1.pdf"
    paper_id = "test_1"
    
    if not os.path.exists(pdf_path):
        pytest.skip(f"Test paper {pdf_path} not found.")
        
    result = extract_sections_from_pdf(pdf_path, paper_id)
    
    for section in result.sections:
        header_lower = section.header.lower()
        # Ensure common noise sections are filtered out (as implemented in extractor)
        assert "introduction" not in header_lower
        assert "reference" not in header_lower
        assert "bibliography" not in header_lower