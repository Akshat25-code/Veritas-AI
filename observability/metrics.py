from datetime import datetime, UTC


METRICS = {
    "total_investigations": 0,
    "total_truth_score": 0,
    "last_updated": None,
    "cache_hits": 0,
    "cache_misses": 0,
}


def record_investigation(truth_score: int):
    METRICS["total_investigations"] += 1
    METRICS["total_truth_score"] += int(truth_score or 0)
    METRICS["last_updated"] = datetime.now(UTC).isoformat()


def record_cache_event(hit: bool):
    if hit:
        METRICS["cache_hits"] += 1
    else:
        METRICS["cache_misses"] += 1
    METRICS["last_updated"] = datetime.now(UTC).isoformat()


def get_metrics():
    total = METRICS["total_investigations"]
    avg = (METRICS["total_truth_score"] / total) if total else 0
    return {
        "total_investigations": total,
        "avg_truth_score": round(avg, 2),
        "last_updated": METRICS["last_updated"],
        "cache_hits": METRICS["cache_hits"],
        "cache_misses": METRICS["cache_misses"],
        "cache_hit_ratio": round(
            (METRICS["cache_hits"] / (METRICS["cache_hits"] + METRICS["cache_misses"]))
            if (METRICS["cache_hits"] + METRICS["cache_misses"]) else 0,
            3,
        ),
    }
