import json
from pathlib import Path
from difflib import SequenceMatcher
from typing import List, Dict, Any

STORE_PATH = Path(__file__).resolve().parents[1] / "data" / "long_term_memory.json"
STORE_PATH.parent.mkdir(parents=True, exist_ok=True)


def _load() -> List[Dict[str, Any]]:
    if not STORE_PATH.exists():
        return []
    try:
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save(items: List[Dict[str, Any]]):
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def add_investigation(query: str, verdict: str, truth_score: int, investigation_id: str):
    items = _load()
    items.append({
        "query": query,
        "verdict": verdict,
        "truth_score": truth_score,
        "investigation_id": investigation_id
    })
    _save(items)


def find_similar(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    items = _load()
    scored = []
    for it in items:
        score = SequenceMatcher(None, query, it.get("query", "")).ratio()
        scored.append((score, it))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [s[1] for s in scored[:top_k]]
