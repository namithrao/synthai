import os
import pytest
from pypdf import PdfReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

from .pdf_extractor import extract_text_from_pdf

@pytest.fixture
def sample_pdf_path(tmp_path):
    # Create a dummy PDF file for testing using reportlab
    pdf_file = tmp_path / "sample.pdf"
    
    c = canvas.Canvas(str(pdf_file), pagesize=letter)
    c.drawString(100, 750, "Hello World")
    c.drawString(100, 730, "This is a test PDF.")
    c.save()
    
    return pdf_file

def test_extract_text_from_pdf_success(sample_pdf_path):
    pages_text = extract_text_from_pdf(sample_pdf_path)
    assert isinstance(pages_text, list)
    assert len(pages_text) == 1
    assert "Hello World" in pages_text[0]
    assert "This is a test PDF." in pages_text[0]