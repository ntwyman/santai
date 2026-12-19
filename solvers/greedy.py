"""Deterministic descending-index first-fit / best-fit."""
import argparse
import heapq
import json
from pathlib import Path
from problem import Instance, load_instance

def solve(instance: Instance, method: str) -> list[list[int]]:
    if method not in ("first_fit", "best_fit"):
        raise ValueError("unknown method")
    W = instance.W
    groups: list[list[int]] = []
    residual: list[int] = []
    # Each heap stores group creation IDs at its residual-capacity level.
    # Lazy stale deletion. Residuals never increase.
    buckets: list[list[int]] = [[] for _ in range(W + 1)]
    for i in range(len(instance.capacities) - 1, -1, -1):
        size = instance.capacities[i]
        chosen = None
        for r in range(size, W + 1):
            h = buckets[r]
            while h and residual[h[0]] != r:
                heapq.heappop(h)
            if h:
                if chosen is None or h[0] < chosen:
                    chosen = h[0]
                if method == "best_fit":
                    break
        if chosen is None:
            chosen = len(groups)
            groups.append([])
            residual.append(W)
        groups[chosen].append(i)
        if size == 0 and residual[chosen] < W:
            # No bucket change; existing entry is already present.
            continue
        if size == 0 and len(groups[chosen]) > 1:
            continue
        residual[chosen] -= size
        heapq.heappush(buckets[residual[chosen]], chosen)
    return groups

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("method", choices=["first_fit", "best_fit"])
    p.add_argument("data")
    p.add_argument("output")
    a = p.parse_args()
    groups = solve(load_instance(a.data), a.method)
    Path(a.output).write_text(json.dumps(groups, separators=(",", ":")) + "\n")

if __name__ == "__main__":
    main()
