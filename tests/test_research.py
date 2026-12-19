import itertools
import json
import random
import unittest
from pathlib import Path
from problem import Instance, load_instance
from solvers.greedy import solve
from solvers.exact_small import solve_exact
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound

ROOT = Path(__file__).resolve().parents[1]

def naive_greedy(instance, method):
    groups = []
    remaining = []
    for i in reversed(range(len(instance.capacities))):
        c = instance.capacities[i]
        fits = [j for j, r in enumerate(remaining) if r >= c]
        if fits:
            j = min(fits, key=lambda j: j if method == "first_fit" else (remaining[j], j))
        else:
            j = len(groups)
            groups.append([])
            remaining.append(instance.W)
        groups[j].append(i)
        remaining[j] -= c
    return groups

def brute(instance):
    """Independent forward-index partition enumeration; no DP or pruning."""
    groups = []
    best = float("inf")
    def visit(i):
        nonlocal best
        if i == len(instance.capacities):
            best = min(best, sum(instance.L + 1 + max(g) for g in groups))
            return
        for g in groups:
            if sum(instance.capacities[j] for j in g) + instance.capacities[i] <= instance.W:
                g.append(i)
                visit(i + 1)
                g.pop()
        groups.append([i])
        visit(i + 1)
        groups.pop()
    visit(0)
    return best

class ResearchTests(unittest.TestCase):
    def test_known_cases(self):
        cases = json.loads((ROOT / "tests/exact_cases.json").read_text())
        for case in cases:
            with self.subTest(case=case["name"]):
                inst = Instance(tuple(case["capacities"]), case["W"], case["L"])
                score, groups = solve_exact(inst)
                self.assertEqual(score, case["optimal_cost"])
                self.assertEqual(brute(inst), score)
                self.assertEqual(validate(inst, groups)["total_cost_minutes"], score)
                self.assertLessEqual(suffix_weight_bound(inst), score)

    def test_exhaustive_and_random(self):
        rng = random.Random(20261219)
        cases = [Instance(c, 5, 3) for n in range(1, 6) for c in itertools.product((0, 2, 3, 5), repeat=n)]
        cases += [Instance(tuple(rng.randint(0, 10) for _ in range(rng.randint(1, 8))), 10, rng.randint(0, 5)) for _ in range(100)]
        for inst in cases:
            exact, groups = solve_exact(inst)
            self.assertEqual(brute(inst), exact)
            self.assertEqual(validate(inst, groups)["total_cost_minutes"], exact)
            self.assertLessEqual(suffix_weight_bound(inst), exact)
            for method in ("first_fit", "best_fit"):
                candidate = solve(inst, method)
                self.assertEqual(candidate, naive_greedy(inst, method))
                self.assertGreaterEqual(validate(inst, candidate)["total_cost_minutes"], exact)

    def test_validator_rejections(self):
        inst = Instance((45, 45, 45))
        for bad in ([[0,1,2]], [[0],[0,1,2]], [[0,1]], [[0,1],[2],[]], [[0,1],[3]], [[False,1],[2]], [[0,1],[2.0]],
                    {"groups":[[0,1],[2]],"total_cost_minutes":1},
                    {"groups":[[0,1],[2]],"group_details":[{}]}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate(inst, bad)

    def test_sample_and_full_metadata(self):
        for filename,n,weight in [("sample_data.json",100,1779),("santas_list_capacities.json",300000,6824638)]:
            inst = load_instance(ROOT / "data" / filename)
            self.assertEqual(len(inst.capacities), n)
            self.assertEqual(sum(inst.capacities), weight)
            self.assertEqual((inst.W, inst.L), (100,3))
            self.assertTrue(set(inst.capacities) <= {2,5,10,15,20,25,30,35,40,45})

    def test_exact_limit(self):
        with self.assertRaises(ValueError):
            solve_exact(Instance((1,)*17))

if __name__ == "__main__":
    unittest.main()
