"""Greedily close each highest remaining index with a nearby exact fill."""
from pathlib import Path
from time import perf_counter
import json
import random

from benchmarks.run_benchmarks import digest, load_instance, Instance, validate, suffix_weight_bound
from solvers.exact_small import solve_exact


def solve(inst, window=400, favor_high=True):
    c, W = inst.capacities, inst.W
    pending = []
    next_index = len(c)-1
    groups = []
    while pending or next_index >= 0:
        stop = max(-1, next_index - window + len(pending))
        pending.extend(range(next_index, stop, -1))
        next_index = stop
        group = [pending.pop(0)]
        target = W - c[group[0]]
        mask = (1 << (target+1))-1
        reachable = 1
        history = []
        for j in pending:
            if reachable >> target:
                break
            history.append(reachable)
            reachable |= (reachable << c[j]) & mask
        need = reachable.bit_length()-1
        if favor_high:
            bits = 1
            for k in range(len(history)-1,-1,-1):
                history[k] = bits
                bits |= (bits << c[pending[k]]) & mask
            take = []
            for k, suffix in enumerate(history):
                size = c[pending[k]]
                if size <= need and (suffix >> (need-size)) & 1:
                    take.append(k)
                    need -= size
            for k in reversed(take):
                group.append(pending.pop(k))
            groups.append(group)
            continue
        for k in range(len(history)-1,-1,-1):
            if not (history[k] >> need) & 1:
                group.append(pending.pop(k))
                need -= c[group[-1]]
        groups.append(group)
    return groups


def test():
    r = random.Random(63)
    cases = [[2]*10,[0]*8,[100,0,99,1],[45,45,5,2,2,2,2,2,5]]
    cases.extend(r.choices([2,*range(5,50,5)],k=9) for _ in range(100))
    loss = []
    for c in cases:
        inst = Instance(tuple(c))
        optimum = solve_exact(inst)[0]
        cost = validate(inst,solve(inst,200))['total_cost_minutes']
        assert cost >= optimum
        loss.append(cost-optimum)
    print('exact matches',loss.count(0),len(loss),'worst loss',max(loss))


if __name__ == '__main__':
    test()
    dest = Path('solutions/experiments/heuristic')
    for path in sorted(Path('data').glob('*.json')):
        full = load_instance(path)
        print(path,digest(path))
        for n in sorted({min(k,len(full.capacities)) for k in (1000,10000,len(full.capacities))}):
            inst = Instance(full.capacities[:n], full.W, full.L)
            lb = suffix_weight_bound(inst)
            for w in (80,99,100,200,400):
                start = perf_counter()
                g = solve(inst,w,favor_high=w >= 100)
                elapsed = perf_counter()-start
                score = validate(inst,g)
                file = dest / f'{n}_{w}.json'
                file.write_text(json.dumps(g,separators=(',',':'))+'\n')
                assert validate(inst,json.loads(file.read_text())) == score
                print(n,w,score,lb,elapsed,digest(file),flush=True)
