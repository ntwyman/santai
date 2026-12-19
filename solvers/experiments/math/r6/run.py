import resource, random, subprocess, sys
from time import perf_counter
from problem import load_instance,Instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound

def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime

def run(c,k,m):
    s=' '.join(map(str,[len(c),*c]))
    return int(subprocess.check_output(['./signature',str(k),str(m)],input=s,text=True))

if __name__=='__main__':
    k,maxn,*modes=map(int,sys.argv[1:])
    if maxn==0:
        rng=random.Random(6158)
        for c in [[2]*12,[100,95,2,2,2,95],[45]*10]+[rng.choices([2]*9+list(range(5,101,5)),k=10) for _ in range(97)]:
            inst=Instance(tuple(c))
            cost,g=solve_exact(inst)
            assert validate(inst,g)['total_cost_minutes']==cost
            for m in modes:
                assert suffix_weight_bound(inst)<=run(c,rng.choice([1,3,16,k]),m)<=cost
        print('100 exact cases passed',modes)
        sys.exit()
    data=load_instance('data/santas_list_capacities.json').capacities
    for n in [100,1000,10000,300000]:
        if n>maxn:break
        c=load_instance('data/sample_data.json').capacities if n==100 else data[:n]
        for m in modes:
            t=perf_counter()
            start=cpu()
            cost=run(c,k,m)
            print(n,k,m,cost,cost-suffix_weight_bound(Instance(c)),round(cpu()-start,4),round(perf_counter()-t,4),flush=True)
