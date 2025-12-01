import json
import sys
from pathlib import Path

# Ensure project root is on path when running as a script
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from orchestrator import Orchestrator


def run_benchmarks(refresh: bool = True):
    bench_path = Path(__file__).resolve().parent / "benchmarks.json"
    with open(bench_path, "r", encoding="utf-8") as f:
        benchmarks = json.load(f)

    orch = Orchestrator()
    results = []
    for item in benchmarks:
        query = item["query"]
        expected_low, expected_high = item["expected_truth_range"]

        out = orch.run(query)
        verdict = json.loads(out["verdict_json"]) if isinstance(out["verdict_json"], str) else out["verdict_json"]
        score = verdict.get("truth_score", 50)
        ok = expected_low <= score <= expected_high
        results.append({
            "query": query,
            "score": score,
            "range": [expected_low, expected_high],
            "pass": ok
        })

    return results


if __name__ == "__main__":
    summary = run_benchmarks()
    print(json.dumps(summary, indent=2))
