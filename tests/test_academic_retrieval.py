import pytest
from unittest.mock import patch, MagicMock
from utils.retrieval.academic import AcademicRetriever


def test_academic_retriever_initialization():
    retriever = AcademicRetriever(timeout=2.0)
    assert retriever.timeout == 2.0


def test_arxiv_search_mock():
    retriever = AcademicRetriever(timeout=1.0)
    fake_atom = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>http://arxiv.org/abs/2101.00001v1</id>
        <title>Quantum Error Correction in Neutral Atom Arrays</title>
        <summary>We demonstrate fault-tolerant quantum operations.</summary>
        <published>2021-01-01T00:00:00Z</published>
        <author><name>Alice Smith</name></author>
      </entry>
    </feed>
    """
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.text = fake_atom

    with patch("requests.get", return_value=mock_resp):
        papers = retriever.search_arxiv("quantum computing", max_results=1)
        assert len(papers) == 1
        assert "Quantum Error Correction" in papers[0]["title"]
        assert papers[0]["tier"] == "S"
        assert papers[0]["source_type"] == "preprint"


def test_pubmed_search_mock():
    retriever = AcademicRetriever(timeout=1.0)

    # Step 1: esearch mock
    mock_search = MagicMock()
    mock_search.status_code = 200
    mock_search.json.return_value = {"esearchresult": {"idlist": ["12345678"]}}

    # Step 2: esummary mock
    mock_summary = MagicMock()
    mock_summary.status_code = 200
    mock_summary.json.return_value = {
        "result": {
            "12345678": {
                "title": "Efficacy of mRNA vaccines against SARS-CoV-2",
                "source": "New England Journal of Medicine",
                "pubdate": "2021 May",
                "authors": [{"name": "Smith J"}]
            }
        }
    }

    with patch("requests.get", side_effect=[mock_search, mock_summary]):
        papers = retriever.search_pubmed("mRNA vaccine", max_results=1)
        assert len(papers) == 1
        assert "mRNA vaccines" in papers[0]["title"]
        assert papers[0]["tier"] == "S"


def test_search_academic_literature_routing():
    retriever = AcademicRetriever(timeout=1.0)
    with patch.object(retriever, "search_pubmed", return_value=[{"title": "Med Paper", "tier": "S"}]):
        with patch.object(retriever, "search_semantic_scholar", return_value=[]):
            papers = retriever.search_academic_literature("vaccine trial", domain="biomedical")
            assert len(papers) >= 1
            assert papers[0]["title"] == "Med Paper"
