"""Shortest path on a union of reverse residual traces."""
from pathlib import Path
import json
import sys
from time import perf_counter
from problem import load_instance, Instance
from validation.validate import validate
from benchmarks.run_benchmarks import digest
from solvers.exact_small import solve_exact
from solvers.greedy import solve


def actions(inst, partition):
    validate(inst, partition)
    moves = bytearray(len(inst.capacities))
    for group in partition:
        free = 100
        for i in sorted(group, reverse=True):
            moves[i] = free
            free -= inst.capacities[i]
    return moves


def splice(inst, partitions):
    assert inst.W == 100 and min(inst.capacities) > 0
    paths = [actions(inst, part) for part in partitions]
    n = len(inst.capacities)
    trace = [bytearray(n) for path in paths]
    assert 0 < len(paths) <= 256
    states = [()] * len(paths)
    costs = [0] * len(paths)
    for i in reversed(range(n)):
        best = {}
        for k, key in enumerate(states):
            if key not in best or costs[k] < costs[best[key]]:
                best[key] = k
        prev = costs.copy()
        for k, path in enumerate(paths):
            key = states[k]
            p = best[key]
            trace[k][i] = p
            r = path[i]
            costs[k] = prev[p] + (i+1+inst.L if r == 100 else 0)
            a = list(key)
            if r != 100:
                a.remove(r)
            if r > inst.capacities[i]:
                a.append(r-inst.capacities[i])
            states[k] = tuple(sorted(a))
    k = costs.index(min(costs))
    chosen = bytearray(n)
    for i in range(n):
        chosen[i] = paths[k][i]
        k = trace[k][i]
    buckets = [[] for _ in range(101)]
    groups = []
    for i in reversed(range(n)):
        r = chosen[i]
        if r == 100:
            g = []
            groups.append(g)
        else:
            g = buckets[r].pop()
        g.append(i)
        buckets[r-inst.capacities[i]].append(g)
    assert validate(inst, groups)['total_cost_minutes'] == min(costs)
    return groups


if __name__ == '__main__':
    for n in range(1,13):
        inst = Instance(tuple(([45,45,10,5,2,30]*2)[:n]))
        opt, exact = solve_exact(inst)
        groups = splice(inst,[solve(inst,'first_fit'),solve(inst,'best_fit'),exact])
        assert validate(inst,groups)['total_cost_minutes'] == opt
    root = Path('solutions/experiments')
    for n in (100,1000,10000,300000):
        data = 'sample_data' if n == 100 else 'santas_list_capacities'
        inst = Instance(load_instance(f'data/{data}.json').capacities[:n])
        files = [root / template.format(n) for template in sys.argv[1:]]
        start = perf_counter()
        groups = splice(inst,(json.loads(f.read_text()) for f in files))
        dest = root / 'lead' / f'splice_{n}_{len(files)}.json'
        dest.write_text(json.dumps(groups,separators=(',',':'))+'\n')
        print(n,validate(inst,json.loads(dest.read_text())),perf_counter()-start,digest(dest),flush=True)
