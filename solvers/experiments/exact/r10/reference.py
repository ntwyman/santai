"""Physical reverse-placement oracle and independent exhaustive checks for RD-007."""
import json
import random
from itertools import product
from pathlib import Path
from time import process_time
from problem import Instance
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from solvers.exact_small import solve_exact
from solvers.experiments.math.r10.counts import bound

THRESHOLDS = (35, 40, 45)


def physical(a):
    states = {(): 0}
    weight = checks = entries = exits = 0
    for i in reversed(range(len(a))):
        x = a[i]
        old_b = (weight+99)//100
        weight += x
        b = (weight+99)//100
        new = {}
        for slots, cost in states.items():
            e = len(slots)-old_b
            for j,r in enumerate((*slots,100)):
                if x > r or (j and slots[j-1] == r):
                    continue
                opened = int(r == 100)
                dest = tuple(sorted((*slots[:j],r-x,*slots[j+1:])))
                e2 = len(dest)-b
                entries += e < 4 <= e2
                exits += e2 < 4 <= e
                assert e2 == e + opened - (b-old_b) and e2 >= 0
                for t in THRESHOLDS:
                    q = sum(s//t for s in slots)
                    q2 = sum(s//t for s in dest)
                    assert q2 <= (100*len(dest)-weight)//t
                    assert opened or x < t or q > 0
                    assert q2 <= q + ((100-x)//t if opened else -(x//t))
                    assert q2-2*e2 <= q-2*e + 2*(b-old_b) - (x>=t)
                checks += 1
                v = cost + (i+4)*opened
                new[dest] = min(v,new.get(dest,v))
        states = new
    return min(states.values()),checks,entries,exits


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    start = process_time()
    rng = random.Random(1007)
    cases = list(product((2,35,40,45), repeat=5))
    cases += [rng.choices([2]+list(range(5,46,5)),k=8) for _ in range(60)]
    cases += [[45]*10,[35]*10,[2]*10]
    checks = entries = exits = strict = 0
    for a in cases:
        inst = Instance(tuple(a))
        opt, groups = solve_exact(inst)
        value, count, up, down = physical(a)
        assert value == opt == validate(inst,groups)['total_cost_minutes']
        lb = bound(a)
        assert suffix_weight_bound(inst) <= lb <= opt
        strict += lb < opt
        checks += count
        entries += up
        exits += down
    print('cases transitions entries exits strict',len(cases),checks,entries,exits,strict)
    print('fixture volume cardinality H4 optimum')
    cases = json.loads(Path('research/exact/r9/cases.json').read_text())
    rows = json.loads(Path('research/exact/r9/paths.json').read_text())
    for idx, (case,row) in enumerate(zip(cases,rows,strict=True)):
        a = case['a']
        inst = Instance(tuple(a))
        opt = validate(inst,row['groups'])['total_cost_minutes']
        assert opt == case['opt']
        lb = bound(a)
        volume = suffix_weight_bound(inst)
        assert volume <= lb <= opt
        print(idx,volume,lb,row['control'],opt)
    print('CPU seconds',round(process_time()-start,3))

if __name__ == '__main__':
    main()
