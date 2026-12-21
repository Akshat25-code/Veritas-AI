"""
Academic & Primary Literature Retrieval Client for Tattvya AI 4.0.

Queries authoritative open-access scientific repositories (arXiv, PubMed, Semantic Scholar)
to ground empirical claims in Tier S peer-reviewed literature.
"""

import urllib.parse
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional
import requests
from utils.cache import GLOBAL_CACHE, cache_key
from observability.metrics import record_cache_event


class AcademicRetriever:
    """Fetches academic literature and citations across arXiv, PubMed, and Semantic Scholar."""

    def __init__(self, timeout: float = 6.0):
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Tattvya-AI-Research-Truth-Engine/4.0 (mailto:tattvya-ai@hackathon.local)"
        }

    def search_arxiv(self, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Queries arXiv API and returns structured paper metadata."""
        ck = cache_key("arxiv", query, max_results)
        cached = GLOBAL_CACHE.get(ck)
        if cached is not None:
            record_cache_event(True)
            return cached
        record_cache_event(False)

        encoded_q = urllib.parse.quote_plus(query)
        url = f"https://export.arxiv.org/api/query?search_query=all:{encoded_q}&start=0&max_results={max_results}"

        results = []
        try:
            resp = requests.get(url, headers=self.headers, timeout=self.timeout)
            if resp.status_code == 200:
                root = ET.fromstring(resp.text)
                # Atom XML namespace
                ns = {"atom": "http://www.w3.org/2005/Atom"}
                for entry in root.findall("atom:entry", ns):
                    title_elem = entry.find("atom:title", ns)
                    summary_elem = entry.find("atom:summary", ns)
                    id_elem = entry.find("atom:id", ns)
                    published_elem = entry.find("atom:published", ns)

                    authors = []
                    for author in entry.findall("atom:author", ns):
                        name_elem = author.find("atom:name", ns)
                        if name_elem is not None and name_elem.text:
                            authors.append(name_elem.text.strip())

                    title = title_elem.text.strip().replace("\n", " ") if title_elem is not None and title_elem.text else "Untitled arXiv Paper"
                    summary = summary_elem.text.strip().replace("\n", " ") if summary_elem is not None and summary_elem.text else ""
                    paper_url = id_elem.text.strip() if id_elem is not None and id_elem.text else "https://arxiv.org"
                    pub_date = published_elem.text[:10] if published_elem is not None and published_elem.text else "Recent"

                    results.append({
                        "name": f"arXiv: {title}",
                        "title": title,
                        "url": paper_url,
                        "summary": summary[:600] + "..." if len(summary) > 600 else summary,
                        "authors": authors[:3],
                        "published": pub_date,
                        "source_type": "preprint",
                        "tier": "S",
                        "reason": "arXiv peer-reviewed/moderated scientific preprint repository"
                    })
        except Exception:
            pass

        GLOBAL_CACHE.set(ck, results)
        return results

    def search_pubmed(self, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Queries NCBI PubMed E-Utilities for peer-reviewed biomedical literature."""
        ck = cache_key("pubmed", query, max_results)
        cached = GLOBAL_CACHE.get(ck)
        if cached is not None:
            record_cache_event(True)
            return cached
        record_cache_event(False)

        results = []
        try:
            # Step 1: ESearch to get PMIDs
            esearch_url = (
                f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
                f"db=pubmed&term={urllib.parse.quote_plus(query)}&retmode=json&retmax={max_results}"
            )
            r1 = requests.get(esearch_url, headers=self.headers, timeout=self.timeout)
            if r1.status_code == 200:
                id_list = r1.json().get("esearchresult", {}).get("idlist", [])
                if id_list:
                    # Step 2: ESummary to get paper titles
                    ids_str = ",".join(id_list)
                    esum_url = (
                        f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?"
                        f"db=pubmed&id={ids_str}&retmode=json"
                    )
                    r2 = requests.get(esum_url, headers=self.headers, timeout=self.timeout)
                    if r2.status_code == 200:
                        summaries = r2.json().get("result", {})
                        for pmid in id_list:
                            doc = summaries.get(pmid)
                            if doc and isinstance(doc, dict):
                                title = doc.get("title", f"PubMed Study {pmid}").rstrip(".")
                                source = doc.get("source", "PubMed Journal")
                                pub_date = doc.get("pubdate", "")
                                results.append({
                                    "name": f"PubMed: {title}",
                                    "title": title,
                                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                                    "summary": f"Published in {source} ({pub_date}). Indexed in NCBI PubMed database.",
                                    "authors": [a.get("name", "") for a in doc.get("authors", [])[:3]],
                                    "published": pub_date,
                                    "source_type": "journal_article",
                                    "tier": "S",
                                    "reason": f"NCBI PubMed indexed medical literature ({source})"
                                })
        except Exception:
            pass

        GLOBAL_CACHE.set(ck, results)
        return results

    def search_semantic_scholar(self, query: str, max_results: int = 3) -> List[Dict[str, Any]]:
        """Queries Semantic Scholar open graph API for cross-disciplinary research papers."""
        ck = cache_key("s2", query, max_results)
        cached = GLOBAL_CACHE.get(ck)
        if cached is not None:
            record_cache_event(True)
            return cached
        record_cache_event(False)

        results = []
        try:
            url = (
                f"https://api.semanticscholar.org/graph/v1/paper/search?"
                f"query={urllib.parse.quote_plus(query)}&limit={max_results}&fields=title,abstract,authors,year,citationCount,url"
            )
            resp = requests.get(url, headers=self.headers, timeout=self.timeout)
            if resp.status_code == 200:
                data = resp.json().get("data", [])
                for paper in data:
                    title = paper.get("title", "Research Paper")
                    abstract = paper.get("abstract") or "Abstract available on Semantic Scholar."
                    paper_url = paper.get("url") or "https://www.semanticscholar.org"
                    citations = paper.get("citationCount", 0)
                    results.append({
                        "name": f"Semantic Scholar: {title}",
                        "title": title,
                        "url": paper_url,
                        "summary": abstract[:600] + "..." if len(abstract) > 600 else abstract,
                        "authors": [a.get("name", "") for a in paper.get("authors", [])[:3]],
                        "published": str(paper.get("year", "N/A")),
                        "citations": citations,
                        "source_type": "peer_reviewed_paper",
                        "tier": "S",
                        "reason": f"Semantic Scholar indexed scientific paper (Citations: {citations})"
                    })
        except Exception:
            pass

        GLOBAL_CACHE.set(ck, results)
        return results

    def search_academic_literature(self, query: str, domain: str = "general", max_total: int = 4) -> List[Dict[str, Any]]:
        """
        Routes query to optimal academic engines based on domain.
        - biomedical -> PubMed first, then Semantic Scholar
        - physics/tech -> arXiv first, then Semantic Scholar
        - other/general -> Semantic Scholar and arXiv
        """
        all_papers: List[Dict[str, Any]] = []

        if domain == "biomedical":
            all_papers.extend(self.search_pubmed(query, max_results=2))
            if len(all_papers) < max_total:
                all_papers.extend(self.search_semantic_scholar(query, max_results=2))
        elif domain in ("physics_astronomy", "technology_ai_crypto"):
            all_papers.extend(self.search_arxiv(query, max_results=2))
            if len(all_papers) < max_total:
                all_papers.extend(self.search_semantic_scholar(query, max_results=2))
        else:
            all_papers.extend(self.search_semantic_scholar(query, max_results=2))
            if len(all_papers) < max_total:
                all_papers.extend(self.search_arxiv(query, max_results=2))

        return all_papers[:max_total]


GLOBAL_ACADEMIC_RETRIEVER = AcademicRetriever()
