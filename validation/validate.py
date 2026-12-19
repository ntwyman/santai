"""Independent feasibility and score checker; never imports a solver."""
import argparse
import json
from pathlib import Path
from problem import Instance, load_instance

def validate(instance: Instance, solution: object) -> dict:
    groups = solution.get("groups") if isinstance(solution, dict) else solution
    if type(groups) is not list or not groups:
        raise ValueError("expected a nonempty list of groups")
    n = len(instance.capacities)
    seen = bytearray(n)
    total = 0
    details = solution.get("group_details") if isinstance(solution, dict) else None
    if details is not None and (type(details) is not list or len(details) != len(groups)):
        raise ValueError("group_details count mismatch")
    total_weight = 0
    for j, group in enumerate(groups):
        if type(group) is not list or not group:
            raise ValueError(f"group {j}: empty or not an array")
        weight, highest = 0, -1
        for i in group:
            if type(i) is not int or not 0 <= i < n:
                raise ValueError(f"group {j}: invalid index {i!r}")
            if seen[i]:
                raise ValueError(f"duplicate index {i}")
            seen[i] = 1
            weight += instance.capacities[i]
            highest = max(highest, i)
        if weight > instance.W:
            raise ValueError(f"group {j}: capacity exceeded ({weight})")
        # Compute directly from round-trip travel physics, independently of solver.
        distance_miles = 10 * (highest + 1)
        travel_minutes = 2 * distance_miles * 60 // 1200
        cost = instance.L + travel_minutes
        total += cost
        total_weight += weight
        if details is not None:
            expected = {"indices": group, "total_weight": weight, "max_index": highest, "cost_minutes": cost}
            if not isinstance(details[j], dict) or any(details[j].get(k) != v for k, v in expected.items()):
                raise ValueError(f"group {j}: incorrect reported details")
    missing = n - sum(seen)
    if missing:
        raise ValueError(f"{missing} missing indices")
    if isinstance(solution, dict) and "total_cost_minutes" in solution and solution["total_cost_minutes"] != total:
        raise ValueError("incorrect reported objective")
    return {"valid": True, "items": n, "groups": len(groups), "total_weight": total_weight, "total_cost_minutes": total}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data")
    p.add_argument("solution")
    a = p.parse_args()
    try:
        result = validate(load_instance(a.data), json.loads(Path(a.solution).read_text()))
    except (ValueError, TypeError, KeyError, OSError) as e:
        p.exit(1, f"INVALID: {e}\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
