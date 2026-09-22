import pytest
import sqlite3
from pathlib import Path
from utils.source_resolver import SourceCredibilityResolver, GLOBAL_SOURCE_RESOLVER


def test_tier1_static_seed_exact_match():
    resolver = SourceCredibilityResolver()
    tier, reason, source = resolver.resolve("nature.com")
    assert tier == "S"
    assert source == "static_seed"

    tier, reason, source = resolver.resolve("https://www.reuters.com/world")
    assert tier == "B"
    assert source == "static_seed"

    tier, reason, source = resolver.resolve("youtube.com")
    assert tier == "F"
    assert source == "static_seed"


def test_tier1_subdomain_matching():
    resolver = SourceCredibilityResolver()
    tier, reason, source = resolver.resolve("https://climate.nasa.gov/news")
    assert tier == "S"
    assert source == "static_seed"

    tier, reason, source = resolver.resolve("https://csail.mit.edu/research")
    assert tier == "A"
    assert source == "static_seed"


def test_tier2_learned_db_persistence(tmp_path):
    test_db = tmp_path / "test_domains.db"
    resolver = SourceCredibilityResolver(db_path=test_db)

    # First lookup should use rule_auditor and persist
    domain = "mohfw.gov.in"
    tier, reason, source = resolver.resolve(domain)
    assert tier == "A"
    assert source == "rule_auditor"

    # Second lookup should hit Tier 2 learned_db
    tier2, reason2, source2 = resolver.resolve(domain)
    assert tier2 == "A"
    assert source2 == "learned_db"
    assert reason2 == reason
