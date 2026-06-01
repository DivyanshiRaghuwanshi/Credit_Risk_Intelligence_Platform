"""
Aggregate timing_artifacts/*.json written by test_nl_questions (profile mode).

Run from raw_kaggle_data/nl_sql_qa after pytest:

  python tests/summarize_timings.py
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent / "timing_artifacts"
    if not root.exists():
        print(f"No folder {root}; run tests with profile timings enabled first.")
        return
    files = sorted(root.glob("*.json"))
    if not files:
        print(f"No JSON files in {root}")
        return

    keys: set[str] = set()
    rows: list[dict[str, float]] = []
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        rows.append(data)
        keys.update(data.keys())

    print(f"Loaded {len(files)} timing records.\n")
    print(f"{'step':<32} {'mean_ms':>10} {'max_ms':>10} {'stdev_ms':>10}")
    print("-" * 66)

    summary: list[tuple[str, float, float, float]] = []
    for key in sorted(keys):
        vals = [r[key] for r in rows if key in r and isinstance(r[key], (int, float))]
        if not vals:
            continue
        mean_v = statistics.mean(vals)
        max_v = max(vals)
        stdev_v = statistics.pstdev(vals) if len(vals) > 1 else 0.0
        summary.append((key, mean_v, max_v, stdev_v))

    summary.sort(key=lambda x: x[1], reverse=True)
    for key, mean_v, max_v, stdev_v in summary:
        print(f"{key:<32} {mean_v:10.2f} {max_v:10.2f} {stdev_v:10.2f}")

    if summary:
        slowest = summary[0][0]
        print(f"\nSlowest step on average: {slowest} ({summary[0][1]:.2f} ms mean)")


if __name__ == "__main__":
    main()
