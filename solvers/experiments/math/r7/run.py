from problem import Instance, load_instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from resource import getrusage, RUSAGE_CHILDREN
import json, random, subprocess, sys

def cpu():
    r = getrusage(RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime

def check(a, k, opt):
    data = ' '.join(map(str, [len(a), *a]))
    results = []
    times = []
    for spec in ['base '+str(k)+' 2'] + ['levels '+str(k)+' '+s for s in ['3 3','4 3','4 4','5 4','5 5']]:
        start = cpu()
        results.append(int(subprocess.check_output(('/tmp/r7'+spec).split(), input=data, text=True)))
        times.append(round(cpu()-start, 5))
    assert results[0] == results[1]
    if opt is not None:
        assert max(results) <= opt, (a, results, opt)
    return results, times

if __name__ == '__main__':
    rng = random.Random(704)
    for _ in range(50):
        a = rng.choices([2]*10+list(range(5,101,5)), k=10)
        inst = Instance(tuple(a))
        opt, groups = solve_exact(inst)
        assert validate(inst,groups)['total_cost_minutes'] == opt
        check(a, rng.choice([1,2,8,64]), opt)
    print('50 exact comparisons passed')
    for i, case in enumerate(json.load(open(sys.argv[1]))):
        print(i,case['opt'],*check(case['a'],512,case['opt']))
    print('sample',*check(load_instance('data/sample_data.json').capacities,512,941))
    data = load_instance('data/santas_list_capacities.json').capacities
    for n in (1000,10000):
        print(n,*check(data[:n],512,None), flush=True)
