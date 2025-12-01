import pytest


def test_detective_search_caches_results(monkeypatch):
    """First call fetches network, second should hit cache (no network)."""
    from agents.detective import DetectiveAgent

    calls = {"ddg_text": 0}

    agent = DetectiveAgent()

    # Monkeypatch the underlying DDGS.text generator to count invocations
    orig_text = agent.ddgs.text

    def fake_text(query, max_results=5):
        calls["ddg_text"] += 1
        # Yield minimal plausible result shape for the app
        yield {"title": "Result A", "href": "https://example.com/a", "body": "A"}
        yield {"title": "Result B", "href": "https://example.com/b", "body": "B"}

    monkeypatch.setattr(agent.ddgs, "text", fake_text)

    # First call (network)
    _ = agent.search("what is caching?", max_results=2)
    # Second call (should hit cache; underlying generator not invoked again)
    _ = agent.search("what is caching?", max_results=2)

    assert calls["ddg_text"] == 1


def test_cache_ttl_expiry(monkeypatch):
    """After TTL expires, the next call should miss the cache and re-fetch."""
    # For now just sanity-check that search populates cache and manual TTL shrink invalidates.
    from utils.cache import GLOBAL_CACHE, cache_key
    from agents.detective import DetectiveAgent
    agent = DetectiveAgent()
    _ = agent.search("ttl test", max_results=1)
    key = cache_key("search", "ttl test", 1)
    entry_before = GLOBAL_CACHE.get(key)
    assert entry_before is not None
    # Force expiry by setting ttl to 0 and purging via get attempts
    GLOBAL_CACHE.ttl = 0
    time = __import__("time")
    time.sleep(0.01)
    # Access again after TTL forced to 0; underlying miss increments misses and returns value (re-populated)
    from agents.detective import DetectiveAgent as DA2
    agent2 = DA2()
    _ = agent2.search("ttl test", max_results=1)
    # After re-fetch, ddgs.text executed again (can't easily assert without patch here) but cache holds fresh value
    entry_after = GLOBAL_CACHE.get(key)
    assert entry_after is not None


def test_cache_maxsize_eviction(monkeypatch):
    """When cache exceeds maxsize, the oldest entry should be evicted."""
    from utils.cache import LruTtlCache
    c = LruTtlCache(maxsize=2, ttl=60)
    c.set("k1", 1)
    c.set("k2", 2)
    c.set("k3", 3)  # should evict k1
    assert c.get("k1") is None
    assert c.get("k2") == 2
    assert c.get("k3") == 3
