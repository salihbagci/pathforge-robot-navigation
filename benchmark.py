"""Median timings on a repeatable warehouse layout."""

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
from statistics import median
from app import demo
from planner import METHODS, search

if __name__ == "__main__":
    print("method,steps,nodes,median_ms")
    for m in METHODS:
        args = demo()
        runs = [search(m, *args) for _ in range(21)]
        r = runs[0]
        print(f"{m},{len(r.path)-1},{len(r.visited)},{median(x.ms for x in runs):.3f}")
