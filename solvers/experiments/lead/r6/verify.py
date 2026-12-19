"""Validate the unchanged partition and independently audit the RD-002 bound."""
import random
import subprocess
from time import perf_counter
from problem import Instance,load_instance
from solvers.exact_small import solve_exact
from validation.lower_bound import suffix_weight_bound
from .pilot import run
from ..r5.certify import check

def audit(inst,k):
    assert inst.W==100 and inst.L==3
    data=' '.join(map(str,(len(inst.capacities),*inst.capacities)))
    return int(subprocess.check_output(['/tmp/r6-audit',str(k)],input=data,text=True))

def test():
    rng=random.Random(6102)
    for j in range(150):
        n=10 if j<100 else 120
        c=rng.choices([2]*14+list(range(5,101,5)),k=n)
        inst=Instance(tuple(c))
        k=rng.choice([1,2,7,64])
        b=audit(inst,k)
        assert b==run(inst,k,2)[0] and b>=suffix_weight_bound(inst)
        if n==10:
            assert b<=solve_exact(inst)[0]
    print('100 oracle and 50 longer replay comparisons passed',flush=True)

def main():
    if not __debug__:raise RuntimeError('Use Python without -O')
    inst=load_instance('data/santas_list_capacities.json')
    old=check('research/lead/round5.json',inst)
    new=check('solutions/incumbent_metadata.json',inst)
    assert old['solution_sha256']==new['solution_sha256']
    assert new['bound_cap']==2048 and new['bound_mode']==2
    test()
    for method in (lambda i,k:run(i,k,2)[0],audit):
        t=perf_counter()
        lb=method(inst,2048)
        print(lb,perf_counter()-t,flush=True)
        assert old['lower_bound_minutes']<=lb==new['lower_bound_minutes']<=new['total_cost_minutes']
    gap=new['total_cost_minutes']-lb
    assert 100*gap/lb==new['gap_percent']
    print('verified',new['total_cost_minutes'],'gap',gap)

if __name__=='__main__':
    main()
