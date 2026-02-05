import pytest
import os
from unittest.mock import patch, MagicMock
from synthai.backend.services.discovery.paper_finder import PaperFinder
from synthai.backend.schemas import SearchQuery, PaperMetadata

@pytest.fixture
def paper_finder():
    return PaperFinder()

def test_generate_query(paper_finder):
    hypothesis = "Does aspirin reduce pain in patients?"
    query = paper_finder.generate_query(hypothesis)
    
    assert isinstance(query, SearchQuery)
    assert query.original_hypothesis == hypothesis
    assert "aspirin" in query.keywords
    assert "pain" in query.keywords
    assert "Does" not in query.keywords  # Stopword check

@patch("requests.get")
def test_search_pmc(mock_get, paper_finder):
    # Mock ESearch response
    mock_esearch_resp = MagicMock()
    mock_esearch_resp.json.return_value = {
        "esearchresult": {
            "idlist": ["12345", "67890"]
        }
    }
    
    # Mock EFetch response (JATS XML)
    mock_efetch_resp = MagicMock()
    mock_efetch_resp.content = b"""
    <pmc-articles>
        <article>
            <front>
                <journal-meta>
                    <journal-title-group>
                        <journal-title>Test Journal</journal-title>
                    </journal-title-group>
                </journal-meta>
                <article-meta>
                    <article-id pub-id-type="pmc">12345</article-id>
                    <title-group>
                        <article-title>Aspirin and Pain</article-title>
                    </title-group>
                    <contrib-group>
                        <contrib>
                            <name><surname>Doe</surname><given-names>John</given-names></name>
                        </contrib>
                    </contrib-group>
                    <abstract>
                        <p>This is a test abstract.</p>
                    </abstract>
                </article-meta>
            </front>
        </article>
    </pmc-articles>
    """
    
    # Configure side_effect for multiple calls
    mock_get.side_effect = [mock_esearch_resp, mock_efetch_resp]
    
    query = SearchQuery(original_hypothesis="test", generated_query="aspirin", keywords=["aspirin"])
    results = paper_finder.search(query)
    
    assert len(results) == 1
    paper = results[0]
    
    assert isinstance(paper, PaperMetadata)
    assert paper.title == "Aspirin and Pain"
    assert paper.pmcid == "12345"
    assert paper.source == "PMC"
    assert "Doe, John" in paper.authors
    assert "test abstract" in paper.abstract

from synthai.backend.services.discovery.relevance_filter import RelevanceFilter

@patch("anthropic.Anthropic")
def test_relevance_filter(mock_anthropic, paper_finder):
    # Mock the Anthropic response
    mock_client = MagicMock()
    mock_anthropic.return_value = mock_client
    
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text='{"pmcid": "12345", "is_relevant": true, "reason": "Matches hypothesis", "confidence_score": 0.9}')]
    mock_client.messages.create.return_value = mock_message
    
    filter = RelevanceFilter(api_key="fake-key")
    paper = PaperMetadata(
        title="Aspirin and Pain",
        authors=["Doe, John"],
        journal="Test Journal",
        publication_date="2023",
        pmcid="12345",
        abstract="This is a test abstract.",
        source="PMC"
    )
    
    result = filter.evaluate("Does aspirin reduce pain?", paper)
    
    assert result.is_relevant is True
    assert result.pmcid == "12345"
    assert result.confidence_score == 0.9

from synthai.backend.services.discovery.content_downloader import ContentDownloader

@patch("requests.get")
def test_content_downloader(mock_get, tmp_path):
    # Mock XML response
    mock_resp = MagicMock()
    mock_resp.content = b"<article>Full Text</article>"
    mock_get.return_value = mock_resp
    
    downloader = ContentDownloader(storage_dir=str(tmp_path))
    path = downloader.download_xml("PMC12345")
    
    assert path is not None
    assert "PMC12345.xml" in path
    assert os.path.exists(path)
    with open(path, "r") as f:
        assert "Full Text" in f.read()
