import json
import hashlib
from pathlib import Path
from difflib import SequenceMatcher
from typing import List, Dict, Any

STORE_PATH = Path(__file__).resolve().parents[1] / "data" / "long_term_memory.json"
STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
FAISS_INDEX_PATH = Path(__file__).resolve().parents[1] / "data" / "faiss_memory.index"

EMB_DIM = 128


def _text_to_vector(text: str):
    """Deterministic hashing embedding (no network) for optional FAISS index."""
    vec = [0.0] * EMB_DIM
    for token in (text or "").lower().split():
        h = int(hashlib.md5(token.encode()).hexdigest(), 16)
        vec[h % EMB_DIM] += 1.0
    norm = sum(v * v for v in vec) ** 0.5 or 1.0
    return [v / norm for v in vec]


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
    # Try FAISS cosine search when available and index is fresh; else SequenceMatcher.
    try:
        import faiss  # type: ignore
        import numpy as np  # type: ignore
        if items:
            xb = np.array([_text_to_vector(it.get("query", "")) for it in items], dtype="float32")
            index = faiss.IndexFlatIP(EMB_DIM)
            index.add(xb)
            xq = np.array([_text_to_vector(query)], dtype="float32")
            _, idx = index.search(xq, min(top_k, len(items)))
            return [items[i] for i in idx[0] if 0 <= i < len(items)]
    except Exception:
        pass
    scored = []
    for it in items:
        score = SequenceMatcher(None, query, it.get("query", "")).ratio()
        scored.append((score, it))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [s[1] for s in scored[:top_k]]
