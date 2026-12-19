"""Independent block certificates at volume-aligned boundaries."""
import json,sys,subprocess,random
from time import perf_counter
from pathlib import Path
from problem import load_instance,Instance
from benchmarks.run_benchmarks import digest
from validation.lower_bound import suffix_weight_bound
from validation.validate import validate
from solvers.exact_small import solve_exact

def blocks(inst,groups):
    total=validate(inst,groups)['total_cost_minutes']
    n=len(inst.capacities)
    tops=set(map(max,groups))
    hi=n
    v=s=0
    parts=[]
    for i in reversed(range(n)):
        v+=s//inst.W
        s+=inst.W*(i in tops)-inst.capacities[i]
        if not i:
            v+=(inst.L+1)*(s//inst.W)
        if not s or not i:
            parts.append((hi,i,v))
            hi=i
            v=0
    assert sum(v for h,l,v in parts)==total-suffix_weight_bound(inst)
    return parts

def run(inst,parts,k,d):
    c=inst.capacities
    assert min(c)>0
    aligned={len(c)}
    s=0
    for i in reversed(range(len(c))):
        s+=c[i]
        if s%inst.W==0:aligned.add(i)
    assert all(h in aligned and 0<=l<h<=len(c) for h,l,v in parts)
    data=' '.join(map(str,[len(c),inst.W,inst.L,len(parts),*c]))+'\n'
    data+=''.join(f'{h} {l} {v}\n' for h,l,v in parts)
    out=subprocess.check_output(['/tmp/santai-blocks',str(k),str(d)],input=data,text=True)
    rows=[tuple(map(int,line.split())) for line in out.splitlines()]
    assert [(h,l) for h,l,v in rows]==[(h,l) for h,l,v in parts]
    return rows

def check():
    rng=random.Random(1450)
    for _ in range(100):
        w=rng.randrange(3,20)
        inst=Instance(tuple(rng.randrange(1,w+1) for _ in range(10)),w,rng.randrange(6))
        opt,g=solve_exact(inst)
        parts=blocks(inst,g)
        rows=run(inst,[(h,l,1000) for h,l,v in parts],rng.choice([1,3,32]),rng.choice([3,4]))
        assert all(0<=b<=v for (_,_,b),(_,_,v) in zip(rows,parts))
        assert suffix_weight_bound(inst)+sum(b for _,_,b in rows)<=opt

def source():
    m=json.loads(Path('research/lead/round4.json').read_text())
    path=Path('data')/m['dataset']
    p=Path(m['solution_file'])
    assert digest(path)==m['dataset_sha256'] and digest(p)==m['solution_sha256']
    inst=load_instance(path)
    return inst,blocks(inst,json.loads(p.read_text()))

if __name__=='__main__':
    check()
    k,d=map(int,sys.argv[1:3])
    for n in (100,1000,10000,300000):
        if n==300000:
            inst,parts=source()
        else:
            inst=Instance(load_instance('data/'+('sample_data' if n==100 else 'santas_list_capacities')+'.json').capacities[:n])
            parts=blocks(inst,json.loads(Path(f'solutions/experiments/lead/splice_{n}_10.json').read_text()))
        t=perf_counter()
        rows=run(inst,parts,k,d)
        print(n,len(parts),sum(v for _,_,v in rows),perf_counter()-t,flush=True)
        if n==300000:
            Path(f'research/lead/r5/b{k}_{d}.txt').write_text(''.join(f'{h} {l} {b}\n' for h,l,b in rows))
