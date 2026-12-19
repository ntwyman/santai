"""Keep excess 0 and 1, pooling costly states first."""
def bound(instance, limit=16):
    W = instance.W
    layers = [{(): 0}, {}]
    far = None
    slack = total = 0
    for i in range(len(instance.capacities)-1, -1, -1):
        c = instance.capacities[i]
        rise = slack < c or i == len(instance.capacities)-1
        slack += W * rise - c
        total += rise * (i+1+instance.L)
        unit = 1 + (instance.L if i == 0 else 0)
        new = [{}, {}]
        next_far = far
        if not rise and layers[1]:
            val = min(layers[1].values())
            if next_far is None or val < next_far:
                next_far = val
        if next_far is not None:
            next_far += 2*unit
        if rise and far is not None:
            new[1][(slack+W,)] = far+unit
        for e, states in enumerate(layers):
            for residual, score in states.items():
                if e <= rise:
                    dest = new[e+1-rise]
                    key = tuple(sorted((*residual, W-c))) if W > c else residual
                    cost = score + (e+1-rise)*unit
                    if cost < dest.get(key, cost+1):
                        dest[key] = cost
                if e >= rise:
                    dest = new[e-rise]
                    cost = score + (e-rise)*unit
                    prev = -1
                    if not c:
                        if cost < dest.get(residual, cost+1):
                            dest[residual] = cost
                        continue
                    for j, r in enumerate(residual):
                        if r < c or r == prev:
                            continue
                        prev = r
                        rest = residual[:j] + residual[j+1:]
                        key = tuple(sorted((*rest, r-c))) if r > c else rest
                        if cost < dest.get(key, cost+1):
                            dest[key] = cost
        for e, dest in enumerate(new):
            if len(dest) > limit:
                pool = (slack + e*W,)
                floor = min(dest.values())
                cheap = {r:s for r,s in dest.items() if s == floor}
                if len(cheap) >= limit or pool in cheap:
                    new[e] = {pool: floor}
                else:
                    cheap[pool] = min(s for s in dest.values() if s > floor)
                    new[e] = cheap
        layers, far = new, next_far
    return total + min(x for x in (far, *(min(d.values(), default=None) for d in layers)) if x is not None)


if __name__ == '__main__':
    import itertools
    from validation.lower_bound import suffix_weight_bound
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
        for limit in (8, 16, 32):
            start = perf_counter()
            value = bound(case, limit)
            assert row['lower_bound_minutes'] <= value <= row['total_cost_minutes']
            print(n, limit, value, value-row['lower_bound_minutes'], round(perf_counter()-start, 4), flush=True)
