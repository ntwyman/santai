"""Pooled residual relaxation, see research/math/proof.md."""
from validation.lower_bound import suffix_weight_bound


def bound(instance, limit=32):
    W = instance.W
    states = {(): 0}
    loose = None
    slack = 0
    total = 0
    for i in range(len(instance.capacities)-1, -1, -1):
        c = instance.capacities[i]
        opens = slack < c or i == len(instance.capacities)-1
        slack += W * opens - c
        total += opens * (i+1+instance.L)
        nxt = {}
        pool = (slack,) if slack else ()
        if opens:
            for residual, score in states.items():
                key = tuple(sorted((*residual, W-c))) if W > c else residual
                if score < nxt.get(key, float('inf')):
                    nxt[key] = score
            if loose is not None:
                nxt[pool] = min(loose, nxt.get(pool, loose))
        elif c == 0:
            nxt = states
        else:
            for residual, score in states.items():
                prev = -1
                for j, r in enumerate(residual):
                    if r < c or r == prev:
                        continue
                    prev = r
                    rest = residual[:j] + residual[j+1:]
                    key = tuple(sorted((*rest, r-c))) if r > c else rest
                    if score < nxt.get(key, score+1):
                        nxt[key] = score
        best = min(states.values(), default=loose)
        loose = (best if loose is None else min(best, loose)) + 1 + (instance.L if i == 0 else 0)
        if len(nxt) > limit:
            nxt = {pool: min(nxt.values())}
        states = nxt
    return total + min(loose, min(states.values(), default=loose))


if __name__ == '__main__':
    import itertools
    import json
    from pathlib import Path
    from time import perf_counter
    from benchmarks.run_benchmarks import digest
    from problem import Instance, load_instance
    from solvers.exact_small import solve_exact
    from validation.validate import validate

    for n in range(1, 7):
        for seq in itertools.product((0, 2, 3, 5), repeat=n):
            case = Instance(seq, 5, n % 4)
            cost, groups = solve_exact(case)
            assert validate(case, groups)['total_cost_minutes'] == cost
            for limit in (1, 32):
                assert suffix_weight_bound(case) <= bound(case, limit) <= cost
    for row in json.loads(Path('benchmarks/results.json').read_text())['runs']:
        if row['solver'] != 'first_fit':
            continue
        path = Path('data') / row['dataset']
        assert digest(path) == row['dataset_sha256']
        case = load_instance(path)
        n = row['prefix_length']
        case = Instance(case.capacities[:n], case.W, case.L)
        assert row['lower_bound_minutes'] == suffix_weight_bound(case)
        if 'solution_file' in row:
            assert validate(case, json.loads(Path(row['solution_file']).read_text()))['total_cost_minutes'] == row['total_cost_minutes']
        for limit in (4, 32, 256, 4096):
            start = perf_counter()
            value = bound(case, limit)
            assert row['lower_bound_minutes'] <= value <= row['total_cost_minutes']
            print(n, limit, value, value-row['lower_bound_minutes'], round(perf_counter()-start, 4), flush=True)
