"""
3-Tier Self-Learning Source Credibility Resolver for Tattvya AI 4.0.

Adopts the LiftMate pattern:
  Tier 1: Static JSON seed table (in-memory, 0 I/O)
  Tier 2: Persistent SQLite cache (1 query, covers all previously learned domains)
  Tier 3: One-time rule/LLM classifier that persists to Tier 2 forever
"""

import sqlite3
import re
from pathlib import Path
from typing import Tuple, Dict, Optional, Any

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "domain_credibility.db"

# Tier 1: Static seed dictionary of accredited institutions
STATIC_SEED_DOMAINS: Dict[str, Tuple[str, str]] = {
    # Grade S: Peer-reviewed & Primary Scientific Databases
    "nature.com": ("S", "Premier peer-reviewed multidisciplinary scientific journal"),
    "science.org": ("S", "AAAS peer-reviewed scientific journal"),
    "cell.com": ("S", "Leading peer-reviewed journal in life sciences"),
    "thelancet.com": ("S", "World-renowned peer-reviewed medical journal"),
    "nejm.org": ("S", "New England Journal of Medicine - gold-standard clinical research"),
    "arxiv.org": ("S", "Cornell University moderated open-access scientific preprint archive"),
    "ncbi.nlm.nih.gov": ("S", "National Center for Biotechnology Information / PubMed"),
    "pubmed.ncbi.nlm.nih.gov": ("S", "NLM peer-reviewed biomedical literature database"),
    "biorxiv.org": ("S", "Cold Spring Harbor Laboratory biological preprint server"),
    "nasa.gov": ("S", "Official US National Aeronautics and Space Administration"),
    "nih.gov": ("S", "National Institutes of Health official research portal"),
    "sec.gov": ("S", "US Securities and Exchange Commission official filings"),

    # Grade A: Government Registries & Major Reference Bodies
    "who.int": ("A", "World Health Organization official global health guidelines"),
    "cdc.gov": ("A", "US Centers for Disease Control and Prevention"),
    "britannica.com": ("A", "Encyclopaedia Britannica verified reference editorial"),
    "stanford.edu": ("A", "Stanford University research publications and archives"),
    "mit.edu": ("A", "Massachusetts Institute of Technology research publications"),
    "ox.ac.uk": ("A", "University of Oxford academic publications"),
    "harvard.edu": ("A", "Harvard University research publications"),
    "un.org": ("A", "United Nations official treaties and statistical databases"),
    "worldbank.org": ("A", "World Bank verified economic and demographic indicators"),
    "wikipedia.org": ("A", "Community-moderated encyclopedia with cited references"),

    # Grade B: Established International Wire Services & Fact-Checkers
    "reuters.com": ("B", "International wire service with rigorous verification standards"),
    "apnews.com": ("B", "Associated Press primary wire service"),
    "afp.com": ("B", "Agence France-Presse international news agency"),
    "politifact.com": ("B", "Poynter-certified non-partisan fact-checking outlet"),
    "snopes.com": ("B", "Established independent fact-checking archive"),
    "factcheck.org": ("B", "Annenberg Public Policy Center verified fact-checker"),

    # Grade C: Mainstream Commercial News Outlets
    "bbc.com": ("C", "British Broadcasting Corporation news service"),
    "nytimes.com": ("C", "Major commercial daily news organization"),
    "wsj.com": ("C", "Wall Street Journal financial and general news"),
    "theguardian.com": ("C", "Mainstream commercial news publisher"),
    "bloomberg.com": ("C", "Commercial financial news service"),
    "forbes.com": ("C", "Commercial business and contributor news platform"),

    # Grade D: Opinion Columns, Self-Published Platforms
    "medium.com": ("D", "Open self-publishing platform with unverified authorship"),
    "substack.com": ("D", "Independent newsletter platform with subjective editorial oversight"),

    # Grade F: User-Generated Media & Unvetted Forums
    "youtube.com": ("F", "User-uploaded video platform with zero peer review"),
    "reddit.com": ("F", "Public discussion forum with anonymous posting"),
    "tiktok.com": ("F", "Short-form video social media platform"),
    "twitter.com": ("F", "Microblogging platform with crowdsourced commentary"),
    "x.com": ("F", "Microblogging platform with crowdsourced commentary"),
}


class SourceCredibilityResolver:
    """3-Tier resolver providing deterministic domain trust classifications."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initializes the SQLite database for Tier 2 persistence."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS learned_domains (
                    domain TEXT PRIMARY KEY,
                    tier TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    source TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def _extract_domain(self, url_or_domain: str) -> str:
        """Extracts clean hostname from URL."""
        cleaned = re.sub(r"^https?://(www\.)?", "", (url_or_domain or "").strip().lower())
        domain = cleaned.split("/")[0].split(":")[0]
        return domain

    def resolve(self, url_or_domain: str) -> Tuple[str, str, str]:
        """
        Resolves domain credibility tier and reason using 3-tier lookup.
        Returns: (tier, reason, resolution_source: 'static_seed' | 'learned_db' | 'rule_auditor')
        """
        domain = self._extract_domain(url_or_domain)
        if not domain:
            return "C", "Unspecified domain", "default"

        # Tier 1: Static Seed Lookup (Exact match)
        if domain in STATIC_SEED_DOMAINS:
            tier, reason = STATIC_SEED_DOMAINS[domain]
            return tier, reason, "static_seed"

        # Tier 1.5: Suffix match on static seed (e.g. *.mit.edu -> mit.edu)
        for seed_d, (tier, reason) in STATIC_SEED_DOMAINS.items():
            if domain.endswith("." + seed_d):
                return tier, f"Accredited subdomain of {seed_d}: {reason}", "static_seed"

        # Tier 2: Learned SQLite Database
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT tier, reason FROM learned_domains WHERE domain = ?", (domain,))
                row = cursor.fetchone()
                if row:
                    return row[0], row[1], "learned_db"
        except Exception:
            pass

        # Tier 3: One-Time Rule & Suffix Auditor
        tier, reason = self._audit_domain(domain)

        # Persist to Tier 2 so it is never queried again
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO learned_domains (domain, tier, reason, source) VALUES (?, ?, ?, ?)",
                    (domain, tier, reason, "rule_auditor")
                )
                conn.commit()
        except Exception:
            pass

        return tier, reason, "rule_auditor"

    def _audit_domain(self, domain: str) -> Tuple[str, str]:
        """Audits an uncataloged domain based on TLD and structural heuristics."""
        if domain.endswith(".gov") or domain.endswith(".gov.uk") or domain.endswith(".gov.in"):
            return "A", f"Official sovereign government domain: {domain}"
        if domain.endswith(".edu") or domain.endswith(".ac.uk"):
            return "A", f"Accredited higher-education institution: {domain}"
        if domain.endswith(".int"):
            return "A", f"International treaty organization: {domain}"
        if domain.endswith(".mil"):
            return "A", f"Official military/defense domain: {domain}"

        # Standard commercial or organizational domain
        if domain.endswith(".org"):
            return "B", f"Non-profit organization domain: {domain}"

        return "C", f"Standard web publisher: {domain}"


GLOBAL_SOURCE_RESOLVER = SourceCredibilityResolver()
