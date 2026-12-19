"""RD-006 dynamic replay. Run only after fixed schedule ablation."""
import json
import random
import subprocess
import sys
from time import perf_counter
from problem import load_instance, Instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from solvers.experiments.lead.r6.pilot import cpu


def run(a, k, look, log=True):
    cmd = ['/tmp/math9control', str(k), '4', '4'] if look < 0 else ['/tmp/math9subset', str(k), str(look)]
    feed = ' '.join(map(str, [len(a), *a]))
    t, u = perf_counter(), cpu()
    row = list(map(int, subprocess.check_output(cmd, input=feed, text=True).split()))
    elapsed = cpu()-u
    if log:
        print(len(a), k, look, *row, round(elapsed, 4), round(perf_counter()-t, 4), flush=True)
    return row[0]


def test():
    rng = random.Random(906)
    for _ in range(40):
        a = rng.choices([2]*7 + [35,40,45]*3 + list(range(5,46,5)), k=10)
        inst = Instance(tuple(a))
        opt, g = solve_exact(inst)
        assert validate(inst, g)['total_cost_minutes'] == opt
        k = rng.choice([1,2,8])
        assert run(a,k,12,False) <= opt
        assert run(a,k,0,False) == run(a,k,-1,False) <= opt
    print('40 exact checks passed')
    with open(sys.argv[1]) as f:
        cases = json.load(f)
    for i, case in enumerate(cases):
        a, k, opt = case['a'], case['k'], case['opt']
        print('fixture', i, opt)
        assert run(a,k,-1,False) == run(a,k,0) <= opt
        assert run(a,k,12) <= opt
    sample = load_instance('data/sample_data.json').capacities
    for look in (0,12):
        assert run(sample,512,look) <= 941


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    data = load_instance('data/santas_list_capacities.json').capacities
    for look in (0,12):
        start = cpu()
        for n in (1000,4000,10000):
            run(data[:n],512,look)
        print('batch CPU',look,round(cpu()-start,4))
