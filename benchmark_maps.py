"""Compare planners across seeded grid layouts; timings are machine-specific."""
import csv
from random import Random
from statistics import median
from planner import CELLS, METHODS, search

def main():
    start, goal = (0, 0), (35, 23)
    rows = []
    for density in (0.0, 0.1, 0.2, 0.3):
        for seed in range(5):
            walls = set(Random(seed).sample(CELLS, int(len(CELLS)*density))) - {start, goal}
            baseline = search("BFS", start, goal, walls)
            for method in METHODS:
                runs = [search(method, start, goal, walls, seed=seed) for _ in range(5)]
                result = runs[0]
                rows.append(dict(density=density, seed=seed, method=method,
                                 reachable=bool(baseline.path), success=bool(result.path),
                                 steps=len(result.path)-1 if result.path else "",
                                 baseline_steps=len(baseline.path)-1 if baseline.path else "",
                                 visited=len(result.visited), median_ms=median(r.ms for r in runs)))
    with open("benchmark_maps_latest.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} planner/map comparisons.")

if __name__ == "__main__":
    main()
