from benchmarks.run_benchmarks import digest, load_instance, validate, Instance, suffix_weight_bound
from solvers.exact_small import solve_exact
from pathlib import Path
from time import perf_counter
import random
import subprocess


def bound(case,mode,k,depth):
    assert case.W*depth<512 and 1<=depth<=4 and k>0
    assert (len(case.capacities)+case.L)*depth<1000000000
    data = ' '.join(map(str,(len(case.capacities),case.W,case.L,*case.capacities)))
    return int(subprocess.check_output(['/tmp/santai-adaptive',str(mode),str(k),str(depth)],input=data,text=True))


if __name__=='__main__':
    rng=random.Random(243)
    for i in range(120):
        w=rng.randrange(1,101)
        inst=Instance(tuple(rng.randrange(w+1) for _ in range(rng.randrange(1,12))),w,rng.randrange(6))
        optimum,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==optimum
        assert suffix_weight_bound(inst)<=bound(inst,i%6,rng.randrange(1,16),rng.randrange(1,5))<=optimum
    print('oracle checks passed')
    for path in (Path('data/sample_data.json'),Path('data/santas_list_capacities.json')):
        full=load_instance(path)
        print(path,digest(path))
        for n in ([100] if len(full.capacities)==100 else [1000,10000,300000]):
            inst=Instance(full.capacities[:n],full.W,full.L)
            lb=suffix_weight_bound(inst)
            for mode,k,depth in [(m,512,3) for m in range(3)]+[(3,1024,3),(4,1024,3),(5,1024,3),(0,512,4),(0,1024,3),(0,1024,4),(3,2048,4),(0,2048,3)] if n<300000 else [(0,2048,3)]:
                t=perf_counter()
                b=bound(inst,mode,k,depth)
                print(n,mode,k,depth,b,b-lb,round(perf_counter()-t,3))
