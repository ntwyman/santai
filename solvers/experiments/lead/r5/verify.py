"""Verify the Round 5 certificate from canonical input with two independent engines."""
import json
import random
import subprocess
from pathlib import Path
from time import perf_counter
from .certify import check
from .tokens import bound
from problem import Instance,load_instance
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from solvers.exact_small import solve_exact

def audit(inst,k):
    assert inst.W==100 and inst.L==3
    c=inst.capacities
    return int(subprocess.check_output(['/tmp/santai-audit',str(k)],
                                       input=' '.join(map(str,(len(c),*c))),text=True))

def test():
    rng=random.Random(123487)
    cases=[[2]*12,[95,2,95,2,95,2,95,2],[2,5,100,2,100,100,100,100,2,5,2]]
    for _ in range(140):
        cases.append(rng.choices([2]*9+list(range(5,101,5)),k=10))
    for c in cases:
        inst=Instance(tuple(c))
        cost,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==cost
        k=rng.choice([1,2,7,64])
        lb=bound(inst,k)
        assert suffix_weight_bound(inst)<=lb<=cost
        assert audit(inst,k)==lb
    for _ in range(40):
        inst=Instance(tuple(rng.choices([2]*10+list(range(5,101,5)),k=120)))
        k=rng.choice([1,2,7,64])
        assert audit(inst,k)==bound(inst,k)
    print('143 exact and 40 longer implementation comparisons passed',flush=True)

def main():
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    inst=load_instance('data/santas_list_capacities.json')
    past=check('research/lead/round4.json',inst)
    meta=check('solutions/incumbent_metadata.json',inst)
    assert meta['bound_method']=='solvers.experiments.lead.r5.tokens.bound'
    assert meta['bound_cap']==2048
    test()
    for solver in (bound,audit):
        t=perf_counter()
        lb=solver(inst,meta['bound_cap'])
        print(solver.__name__,lb,perf_counter()-t,flush=True)
        assert lb==meta['lower_bound_minutes']>=past['lower_bound_minutes']
    score=meta['total_cost_minutes']
    assert lb<=score<=past['total_cost_minutes']
    assert 100*(score-lb)/lb==meta['gap_percent']
    print('verified',score,'gap',score-lb)
if __name__=='__main__':main()
