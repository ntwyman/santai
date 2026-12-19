"""Loss-budget residual multiset DP."""
from problem import Instance, load_instance
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from solvers.exact_small import solve_exact
from benchmarks.run_benchmarks import digest
from pathlib import Path
from itertools import product
from time import perf_counter
import json
import random


def optimize(inst, width=None):
    c, w = inst.capacities, inst.W
    candidate = None
    if width is None:
        candidate, _, _ = optimize(inst, 128)
        cap = validate(inst, candidate)['total_cost_minutes'] - suffix_weight_bound(inst) - 1
    reachable = 1
    waste = []
    for x in c:
        waste.append([r+1 - (reachable & ((1<<(r+1))-1)).bit_length() for r in range(w+1)])
        reachable = (reachable | (reachable << x)) & ((1<<(w+1))-1)
    suffix = [sum(c)]
    for x in c:
        suffix.append(suffix[-1]-x)
    layers = [{(): (0, None, None)}]
    weight = 0
    for i in reversed(range(len(c))):
        x = c[i]
        weight += x
        bound = max(1, (weight+w-1)//w)
        new = {}
        penalties = {}
        def penalty(d):
            if d not in penalties:
                penalties[d] = sum((max(1,(s+d+w-1)//w) - max(1,(s+w-1)//w))*(1+inst.L*(k==0))
                                   for k,s in enumerate(suffix[:i]))
            return penalties[d]
        for state, (loss, _, _) in layers[-1].items():
            for j in range(len(state)+1):
                opening = j == len(state)
                if opening:
                    after = state + (w-x,)
                else:
                    if state[j] < x or (j and state[j] == state[j-1]):
                        continue
                    after = state[:j] + (state[j]-x,) + state[j+1:]
                key = tuple(sorted(after))
                val = loss + (len(key)-bound)*(1 + inst.L*(i == 0))
                if width is None and val > cap:
                    continue
                if width is None and val + penalty(sum(waste[i][r] for r in key)) > cap:
                    continue
                if key not in new or val < new[key][0]:
                    new[key] = val, state, j
        if width and len(new) > width:
            keys = sorted(new, key=lambda k: (new[k][0], len(k), k))[:width]
            new = {k: new[k] for k in keys}
        if not new:
            assert candidate is not None
            return candidate, cap+1, sum(map(len,layers))
        if sum(map(len,layers))+len(new) > 1000000:
            raise MemoryError
        layers.append(new)
    key = min(new, key=lambda k: new[k][0])
    loss = new[key][0]
    actions = []
    for layer in layers[:0:-1]:
        _, key, j = layer[key]
        actions.append(j)
    bins = []
    for i in reversed(range(len(c))):
        j = actions[i]
        if j == len(bins):
            bins.append((w, []))
        r, group = bins[j]
        group.append(i)
        bins[j] = r-c[i], group
        bins.sort(key=lambda pair: pair[0])
    return [g for _, g in bins], loss, sum(map(len,layers))


def check(inst, width=None):
    t = perf_counter()
    groups, loss, count = optimize(inst, width)
    elapsed = perf_counter()-t
    score = validate(inst, groups)['total_cost_minutes']
    assert score == suffix_weight_bound(inst)+loss
    if len(inst.capacities) <= 16:
        assert score == solve_exact(inst)[0]
    return groups, score, count, elapsed


if __name__ == '__main__':
    for n in range(1,7):
        for seq in product((0, 2, 3, 5), repeat=n):
            check(Instance(seq, 5))
    rng = random.Random(42)
    for _ in range(100):
        check(Instance(tuple(rng.randrange(101) for _ in range(10)),100,rng.randrange(6)))
    print("oracle checks passed")
    for path in (Path('data/sample_data.json'), Path('data/santas_list_capacities.json')):
        full = load_instance(path)
        print(path,digest(path))
        for n in (12,16,20,24,28,32,48,64,80,100):
            inst = Instance(full.capacities[:n], full.W, full.L)
            try:
                groups, score, count, elapsed = check(inst)
            except MemoryError:
                print(n,'state limit')
                continue
            dest = Path(f'solutions/experiments/exact/{path.stem}-{n}.json')
            dest.write_text(json.dumps(groups)+'\n')
            assert validate(inst,json.loads(dest.read_text()))['total_cost_minutes'] == score
            print(n,score,count,round(elapsed,5),suffix_weight_bound(inst))
