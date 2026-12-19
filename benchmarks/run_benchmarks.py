"""Reproducible serial benchmark; output JSON and independently checked candidates."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
from time import perf_counter
from problem import load_instance, Instance
from solvers.greedy import solve
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", nargs="+", default=["data/sample_data.json", "data/santas_list_capacities.json"])
    p.add_argument("--prefixes", nargs="*", type=int, default=[1000, 10000])
    p.add_argument("--output", default="benchmarks/results.json")
    p.add_argument("--solutions", default="solutions")
    args = p.parse_args()
    dest = Path(args.solutions)
    dest.mkdir(parents=True, exist_ok=True)
    out = {"python": platform.python_version(), "platform": platform.platform(), "timing": "single wall-clock solver run; excludes loading, validation and serialization", "runs": []}
    for name in args.data:
        path = Path(name)
        full = load_instance(path)
        for n in sorted({len(full.capacities), *(k for k in args.prefixes if 0 < k < len(full.capacities))}):
            inst = Instance(full.capacities[:n], full.W, full.L)
            lb = suffix_weight_bound(inst)
            for method in ("first_fit", "best_fit"):
                start = perf_counter()
                groups = solve(inst, method)
                elapsed = perf_counter() - start
                score = validate(inst, groups)
                cost = score["total_cost_minutes"]
                assert cost >= lb
                row = dict(score, dataset=path.name, dataset_sha256=digest(path), prefix_length=n, solver=method,
                           lower_bound_minutes=lb, gap_percent=100 * (cost - lb) / lb, runtime_seconds=round(elapsed, 6),
                           optimality="proved_by_bound" if cost == lb else "not_proved")
                if n == len(full.capacities):
                    file = dest / (path.stem + "_" + method + ".json")
                    file.write_text(json.dumps(groups, separators=(",", ":")) + "\n")
                    # Check actual saved bytes, not just the in-memory result.
                    assert validate(inst, json.loads(file.read_text())) == score
                    row.update(solution_file=str(file), solution_sha256=digest(file))
                out["runs"].append(row)
                print(f"{path.name:30} {n:7} {method:9} cost={cost:12} LB={lb:12} gap={row['gap_percent']:.6f}% {elapsed:.3f}s", flush=True)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(out, indent=2) + "\n")

if __name__ == "__main__":
    main()
