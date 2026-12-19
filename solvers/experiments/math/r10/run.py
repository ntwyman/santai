import json
from pathlib import Path
import random
from time import process_time,perf_counter

from problem import load_instance,Instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from .counts import bound,physical


def run():
    rng=random.Random(1007)
    cases=[[35]*10,[45]*11,[2]*10,[45,35,40,2]*2]
    for _ in range(64):
        cases.append(rng.choices([2]*7+list(range(5,46,5))+[35,40,45]*3,k=9))
    for a in cases:
        inst=Instance(tuple(a))
        opt,g=solve_exact(inst)
        assert opt==physical(a)==validate(inst,g)['total_cost_minutes']
        assert suffix_weight_bound(inst)<=bound(a)<=opt
    print(len(cases),'physical and subset checks passed')
    rows=Path('research/exact/r9/results.txt').read_text().splitlines()[1:]
    for i,row in enumerate(json.loads(Path('research/exact/r9/cases.json').read_text())):
        a=row['a']
        val=bound(a)
        assert val<=row['opt']
        print(i,len(a),suffix_weight_bound(Instance(tuple(a))),val,rows[i].split()[5],row['opt'])
    data=load_instance('data/santas_list_capacities.json').capacities
    sample=load_instance('data/sample_data.json').capacities
    for a,control in [(sample,941),(data[:1000],115220),(data[:4000],1799493),(data[:10000],11271123)]:
        start,wall=process_time(),perf_counter()
        val=bound(a)
        print(len(a),suffix_weight_bound(Instance(tuple(a))),val,control,round(process_time()-start,4),round(perf_counter()-wall,4))
        if len(a)==100:
            assert val<=941


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run()
