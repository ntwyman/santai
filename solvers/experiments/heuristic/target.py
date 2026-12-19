"""Bidirectional boundary search over real or reserved items."""
from pathlib import Path
from time import perf_counter
import random, subprocess, json, sys
from problem import load_instance, Instance
from validation.validate import validate
from solvers.exact_small import solve_exact
from solvers.greedy import solve


def improve(inst, groups, width):
    score = validate(inst, groups)['total_cost_minutes']
    c=inst.capacities
    assert min(c)>0 and inst.W==100 and inst.L==3
    entries=[(0,0)]*len(c)
    batches={}
    for g in groups:
        free=100
        twos=sorted((i for i in g if c[i]==2 and i>640),reverse=True)
        for k in range(0,len(twos)-4,5):
            batches[twos[k]]=twos[k:k+5]
            for j in twos[k+1:k+5]:
                batches[j]=[]
        for i in sorted(g,reverse=True):
            size=sum(c[j] for j in batches.get(i,[i]))
            if size:
                entries[i]=(size,free)
                free-=size
    data=str(len(c))+'\n'+''.join(f'{x} {r}\n' for x,r in entries)
    out=subprocess.check_output(['/tmp/santai-target',str(width)],input=data,text=True,
                                stderr=subprocess.DEVNULL if len(c)<100 else None)
    slots=[[] for _ in range(101)]
    result=[]
    for i,r in reversed(list(enumerate(map(int,out.split())))):
        if not r:continue
        if r==100:
            g=[]
            result.append(g)
        else:
            g=slots[r].pop()
        g.extend(batches.get(i,[i]))
        slots[r-entries[i][0]].append(g)
    assert validate(inst,result)['total_cost_minutes']<=score
    return result


if __name__=='__main__':
    width=int(sys.argv[1])
    rng=random.Random(825)
    for c in [[2]*10,[45]*8,[40,40,30,30,30,30]]+[rng.choices([2,*range(5,50,5)],k=10) for _ in range(25)]:
        inst=Instance(tuple(c))
        opt,g=solve_exact(inst)
        for initial in (g,solve(inst,'first_fit')):
            assert validate(inst,improve(inst,initial,width))['total_cost_minutes']>=opt
    dest=Path('solutions/experiments/heuristic')
    for n in (100,1000,10000,300000):
        dataset='sample_data' if n==100 else 'santas_list_capacities'
        inst=Instance(load_instance(f'data/{dataset}.json').capacities[:n])
        path=Path('solutions/santas_list_capacities_round4.json') if n==300000 else dest/f'guided_{n}_320_100.json'
        initial=json.loads(path.read_text())
        start=perf_counter()
        result=improve(inst,initial,width)
        elapsed=perf_counter()-start
        out=dest/f'target_{n}_{width}.json'
        out.write_text(json.dumps(result,separators=(',',':'))+'\n')
        print(n,validate(inst,initial)['total_cost_minutes'],validate(inst,json.loads(out.read_text()))['total_cost_minutes'],elapsed,flush=True)
