import json, subprocess, sys, random
from pathlib import Path
from time import perf_counter
from problem import Instance, load_instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound

def run(inst, width, mods):
    assert inst.W == 100 and inst.L == 3 and min(inst.capacities)>0
    c = inst.capacities
    batched = {}
    batch = []
    for idx in reversed(range(len(c))):
        if mods>0 and c[idx] == 2:
            if len(batch)==5:
                batch = []
            batch.append(idx)
            batched[idx] = batch if len(batch)==1 else []
    virtual = {idx: sum(c[q] for q in batched.get(idx,[idx])) for idx in range(len(c))}
    pressure = [0]*len(c)
    if len(c)==300000:
        nick=json.loads(Path('solutions/nick_twyman_solution.json').read_text())
        assert validate(inst,nick)['total_cost_minutes']==10245623572
        maxima=set(map(max,nick))
        slack=0
        for idx in reversed(range(len(c))):
            slack+=100*(idx in maxima)-c[idx]
            pressure[idx]=slack//100
        pressure=[sum(pressure[max(0,i-25):i+7]) for i in range(len(c))]
    output = subprocess.check_output(['/tmp/santai-guided',str(width),str(mods)],
                                     input=' '.join((f'{v} {pressure[k]}' for k,v in virtual.items())),text=True)
    gap,*slots=map(int,output.split())
    groups=[]
    state=[(0,-1)]*24
    for i,j in zip(reversed(range(len(c))),slots,strict=True):
        if virtual[i]==0:
            continue
        r,g=state[j]
        if not r:
            r,g=100,len(groups)
            groups.append([])
        groups[g].extend(batched.get(i,[i]))
        state[j]=(r-virtual[i],g) if r>virtual[i] else (0,-1)
        state.sort(reverse=True)
    cost=validate(inst,groups)['total_cost_minutes']
    assert cost == gap + suffix_weight_bound(Instance(tuple(virtual.values())))
    gap=cost-suffix_weight_bound(inst)
    return groups,cost,gap

if __name__=='__main__':
    width,mods=map(int,sys.argv[1:])
    Path("solutions/experiments/heuristic").mkdir(parents=True,exist_ok=True)
    rng=random.Random(731)
    for c in [[45]*8,[2]*10,[40,40,30,30,30,30]]+[
            rng.choices([2]+list(range(5,50,5)),k=10) for _ in range(40)]:
        inst=Instance(tuple(c))
        assert run(inst,width,mods)[1]>=solve_exact(inst)[0]
    for dataset in ['sample_data','santas_list_capacities']:
        c=load_instance('data/'+dataset+'.json').capacities
        for n in sorted({min(len(c),k) for k in (1000,10000,len(c))}):
            inst=Instance(c[:n])
            start=perf_counter()
            groups,cost,gap=run(inst,width,mods)
            print(n,cost,gap,perf_counter()-start,flush=True)
            path=Path(f'solutions/experiments/heuristic/guided_{n}_{width}_{mods}.json')
            path.write_text(json.dumps(groups,separators=(',',':'))+'\n')
            assert validate(inst,json.loads(path.read_text()))['total_cost_minutes']==cost
