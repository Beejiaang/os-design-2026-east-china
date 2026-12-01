"""Recompute the two predeclared RC5 time blocks from per-run files."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from analysis.core import analyze, compare
from experiments.validate_regression import SCENARIOS


def summarize(root):
    blocks = {}
    seen = set()
    completed = eligible = 0
    for block in ("A", "B"):
        baseline = None
        outcomes = []
        scenarios = [(name, root / block / name) for name, _, _ in SCENARIOS]
        scenarios.append(("affinity", root / (block + "-affinity")))
        for name, path in scenarios:
            result = analyze(path / "experiment")
            expected = 15 if name == "affinity" else 5
            expected_total = expected + expected // 5
            if (not result["complete"] or result["issues"] or len(result["eligible"]) != expected or
                    result["finalized_count"] != expected_total or
                    any("warmup" not in row["reasons"] for row in result["excluded"])):
                raise ValueError(f"Incomplete experiment: {block}/{name}")
            ids = {row["run_id"] for row in result["eligible"] + result["excluded"]}
            if len(ids) != expected_total or seen.intersection(ids):
                raise ValueError(f"Duplicate run IDs in {block}/{name}")
            seen.update(ids)
            completed += expected_total
            eligible += expected
            if name == "baseline":
                baseline = result
                start = min(row["timestamp_utc"] for row in result["eligible"])
                continue
            policy = compare(baseline, result)
            if policy["minimum"] != 5 or policy["threshold"] != 0.15:
                raise ValueError("Comparison policy differs from the preregistered rule")
            comparison, = [row for row in policy["comparisons"] if row["quota_percent"] == 100]
            outcomes.append({"scenario": name, **comparison})
        blocks[block] = {"first_measured_at": start, "comparisons": outcomes}
    return {"source": "af02c37", "minimum": 5, "threshold": 0.15, "completed": completed,
            "eligible": eligible, "warmups": completed - eligible, "blocks": blocks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(summarize(args.directory), indent=2) + "\n", encoding="utf-8", newline="\n")
