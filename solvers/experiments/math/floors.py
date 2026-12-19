"""Nested conditional floors with path-based targeting."""
import random
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from benchmarks.run_benchmarks import digest
from problem import Instance, load_instance
from validation.lower_bound import suffix_weight_bound
from solvers.exact_small import solve_exact
from validation.validate import validate


def run(inst, binary, k, d, src, dest, boost=None):
    seq = (len(inst.capacities),inst.W,inst.L,*inst.capacities)
    data = ' '.join(map(str,seq))
    if boost is not None:
        data+=' '+' '.join(map(str,boost))
    return subprocess.check_output([binary,str(int(boost is not None)),str(k),str(d),src,dest],
                                   input=data,text=True)


def focus(inst, trace, k):
    b = [0]*len(inst.capacities)
    for line in trace.splitlines()[1:]:
        i,t,e,cost = map(int,line.split())
        if t in (1,2):
            for j in range(max(0,i-4),min(len(b),i+12)):
                b[j]=k
    return b


def describe(start, trace):
    print(trace.splitlines()[0],Counter(int(line.split()[1]) for line in trace.splitlines()[1:]),
          round(perf_counter()-start,3),flush=True)


def check(inst,k,d,root,log=False):
    start=perf_counter()
    a=run(inst,'/tmp/santai-mfloors',k,d,'-',root/'a')
    if log:
        describe(start,a)
    start=perf_counter()
    b=run(inst,'/tmp/santai-mwide',k,d,root/'a',root/'b',focus(inst,a,k))
    if log:
        describe(start,b)
    lb,nb=[int(t.splitlines()[0]) for t in [a,b]]
    assert suffix_weight_bound(inst)<=lb<=nb
    return nb


if __name__=='__main__':
    with TemporaryDirectory() as temp:
        root=Path(temp)
        rng=random.Random(9443)
        for i in range(100):
            w=rng.randint(1,100)
            inst=Instance(tuple(rng.randint(0,w) for _ in range(10)),w,rng.randrange(7))
            optimum,g=solve_exact(inst)
            assert validate(inst,g)['total_cost_minutes']==optimum
            assert check(inst,rng.choice([1,3,16]),rng.randint(1,4),root)<=optimum
        print('100 oracle comparisons passed',flush=True)
        for n in [100,1000,10000,300000]:
            path=Path('data/sample_data.json' if n==100 else 'data/santas_list_capacities.json')
            inst=Instance(load_instance(path).capacities[:n])
            print(n,digest(path),flush=True)
            check(inst,2048,3,root,True)
