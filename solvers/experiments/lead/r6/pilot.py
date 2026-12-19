from problem import Instance,load_instance
from validation.lower_bound import suffix_weight_bound
from solvers.exact_small import solve_exact
from validation.validate import validate
from time import perf_counter
from resource import getrusage,RUSAGE_CHILDREN
import random,subprocess,sys

def run(inst,k,mode):
    assert inst.W==100 and inst.L==3
    data=' '.join(map(str,(len(inst.capacities),*inst.capacities)))
    cmd=['/tmp/r6-trace',str(k)] if mode=='trace' else ['/tmp/r6-shadow',str(k),str(mode)]
    return list(map(int,subprocess.check_output(cmd,input=data,text=True).split()))

def cpu():
    r=getrusage(RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime

if __name__=='__main__':
    rng=random.Random(6002)
    for c in [[2]*12,[95,2,95,2,2,2,95,95,2],[55]*11]+[rng.choices([2]*10+list(range(5,101,5)),k=10) for _ in range(80)]:
        inst=Instance(tuple(c))
        opt,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==opt
        k=rng.choice([1,2,7,64])
        results=[run(inst,k,m)[-1] for m in ('trace',0,1,2)]
        assert results[0]==results[1] and all(suffix_weight_bound(inst)<=v<=opt for v in results)
    print('83 oracle cases passed',flush=True)
    c=load_instance('data/santas_list_capacities.json').capacities
    for n in (100,1000,10000,300000):
        inst=load_instance('data/sample_data.json') if n==100 else Instance(c[:n])
        for mode in sys.argv[2:]:
            t=perf_counter();a=cpu()
            values=run(inst,int(sys.argv[1]),mode)
            print(n,sys.argv[1],mode,*values,round(cpu()-a,3),round(perf_counter()-t,3),flush=True)
