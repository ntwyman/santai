from pathlib import Path
from problem import Instance,load_instance
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from solvers.exact_small import solve_exact
from time import perf_counter
import random,sys,subprocess

def bound(inst,k):
    assert inst.W==100 and inst.L==3
    data=' '.join(map(str,(len(inst.capacities),*inst.capacities)))
    return int(subprocess.check_output(['/tmp/santai-tokens',str(k)],input=data,text=True))

if __name__=='__main__':
    k=int(sys.argv[1])
    rng=random.Random(559)
    for seq in [[2]*12,[100,2,95,2,2,95],[95,95,95,2,2,2,2,2,2]]+[
        rng.choices([2]*9+list(range(5,101,5)),k=10) for _ in range(160)]:
        inst=Instance(tuple(seq))
        cost,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==cost
        assert suffix_weight_bound(inst)<=bound(inst,rng.choice([1,3,k]))<=cost
    print('163 exact cases passed',flush=True)
    c=load_instance('data/santas_list_capacities.json').capacities
    for n in (100,1000,10000,300000):
        inst=load_instance('data/sample_data.json') if n==100 else Instance(c[:n])
        start=perf_counter()
        b=bound(inst,k)
        print(n,b,b-suffix_weight_bound(inst),perf_counter()-start,flush=True)
