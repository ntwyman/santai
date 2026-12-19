"""Suffix-weight lower bound. Independent of solver output."""
import argparse
import json
from problem import Instance, load_instance

def suffix_weight_bound(instance: Instance) -> int:
    suffix_weight = 0
    bound = 0
    for c in reversed(instance.capacities):
        suffix_weight += c
        # Even an all-zero nonempty suffix needs at least one group.
        bound += max(1, (suffix_weight + instance.W - 1) // instance.W)
    return bound + instance.L * max(1, (suffix_weight + instance.W - 1) // instance.W)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data")
    a = p.parse_args()
    print(json.dumps({"lower_bound_minutes": suffix_weight_bound(load_instance(a.data)), "method": "suffix_weight"}))

if __name__ == "__main__":
    main()
