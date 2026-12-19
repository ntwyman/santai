"""Packed seven-bundle bound with exact-fit exchange."""
import subprocess,sys,random
from time import perf_counter
from problem import Instance, load_instance
from validation.validate import validate
from solvers.exact_small import solve_exact
from validation.lower_bound import suffix_weight_bound

def bound(inst,mode,k,d):
    c=inst.capacities
    data=' '.join(map(str,(len(c),inst.W,inst.L,*c)))
    return int(subprocess.check_output(['/tmp/santai-combined',str(mode),str(k),str(d)],input=data,text=True))

if __name__=='__main__':
    mode,k,d=map(int,sys.argv[1:])
    rng=random.Random(947)
    for _ in range(100):
        w=rng.randrange(1,26)
        inst=Instance(tuple(rng.randrange(w+1) for _ in range(10)),w,rng.randrange(8))
        opt,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==opt
        assert suffix_weight_bound(inst)<=bound(inst,mode,rng.choice([1,3,k]),d)<=opt
    for n in [100,1000,10000,300000]:
        name='sample_data' if n==100 else 'santas_list_capacities'
        inst=Instance(load_instance(f'data/{name}.json').capacities[:n])
        start=perf_counter()
        b=bound(inst,mode,k,d)
        print(n,b,b-suffix_weight_bound(inst),perf_counter()-start,flush=True)
