"""Independent audit. Run from repository root with binaries built by round7.sh."""
import json
import random
import subprocess
import sys
from pathlib import Path
from time import perf_counter

from problem import Instance, load_instance
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from solvers.exact_small import solve_exact
from ..r5.certify import check
from ..r6.pilot import cpu

def calc(a, k, t, charge, engine='audit'):
    raw = ' '.join(map(str, (len(a), *a)))
    cmd = ['/tmp/r7-'+engine, str(k), str(t), str(charge)]
    return int(subprocess.check_output(cmd, input=raw, text=True))

def fixtures():
    cases = json.loads(Path('research/exact/r7/cases.json').read_text())
    for case in cases:
        a = case['a']
        # Each heavy item requires a separate maximum at least its own index.
        groups = [[i] for i, x in enumerate(a) if x > 50]
        groups[-1].extend(i for i, x in enumerate(a) if x <= 50)
        score = validate(Instance(tuple(a)), groups)['total_cost_minutes']
        assert score == case['opt'] == sum(i+4 for i,x in enumerate(a) if x>50)
        yield a, score, 512
    rng = random.Random(704)
    for _ in range(40):
        a = rng.choices([2]*8+list(range(5,101,5)), k=10)
        inst = Instance(tuple(a))
        opt, groups = solve_exact(inst)
        assert validate(inst, groups)['total_cost_minutes'] == opt
        yield a, opt, rng.choice([1, 4, 32])

def test():
    for j, (a, opt, k) in enumerate(fixtures()):
        values = []
        for t, charge in [(3,3), (4,3), (4,4), (5,5)]:
            v = calc(a,k,t,charge)
            assert v == calc(a,k,t,charge,'levels')
            assert suffix_weight_bound(Instance(tuple(a))) <= v <= opt
            values.append(v)
        if k == 512:
            print(j, opt, *values)
    print(j+1, 'oracle checks passed', flush=True)

def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    inst = load_instance('data/santas_list_capacities.json')
    meta = check('research/lead/round7.json', inst)
    current = check('solutions/incumbent_metadata.json', inst)
    assert current['lower_bound_minutes'] == meta['lower_bound_minutes']
    assert meta['lower_bound_minutes'] <= current['total_cost_minutes'] <= meta['total_cost_minutes']
    old = check('research/lead/round6.json', inst)
    assert old['solution_sha256'] == meta['solution_sha256']
    assert (meta['bound_cap'], meta['bound_threshold'], meta['bound_charge']) == (2048,4,4)
    lb = meta['lower_bound_minutes']
    assert old['lower_bound_minutes'] <= lb <= meta['total_cost_minutes']
    assert 100*(meta['total_cost_minutes']-lb)/lb == meta['gap_percent']
    test()
    for a in (load_instance('data/sample_data.json').capacities,
              inst.capacities[:1000], inst.capacities[:10000], inst.capacities):
        for engine in sys.argv[1:] or ['audit','levels']:
            start, wall = cpu(), perf_counter()
            v = calc(a,2048,4,4,engine)
            print(len(a), engine, v, round(cpu()-start,3), round(perf_counter()-wall,3), flush=True)
            assert v == {100:941, 1000:115237, 10000:11271241, 300000:lb}[len(a)]

if __name__ == '__main__':
    main()
