import json, subprocess, sys, random
from pathlib import Path
from time import perf_counter
from problem import Instance, load_instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound

def run(inst, width, mods, pressure):
    assert inst.W == 100 and inst.L == 3 and min(inst.capacities)>0
    c = inst.capacities
    output = subprocess.check_output(['/tmp/santai-forecast',str(width),str(mods),str(pressure)],
                                     input=' '.join(map(str,c)),text=True)
    gap,*slots=map(int,output.split())
    groups=[]
    state=[(0,-1)]*20
    for i,j in zip(reversed(range(len(c))),slots,strict=True):
        r,g=state[j]
        if not r:
            r,g=100,len(groups)
            groups.append([])
        groups[g].append(i)
        state[j]=(r-c[i],g) if r>c[i] else (0,-1)
        state.sort()
    cost=validate(inst,groups)['total_cost_minutes']
    assert cost==suffix_weight_bound(inst)+gap
    return groups,cost,gap

if __name__=='__main__':
    width,mods,pressure=map(int,sys.argv[1:])
    Path("solutions/experiments/lead").mkdir(parents=True,exist_ok=True)
    rng=random.Random(731)
    for c in [[45]*8,[2]*10,[40,40,30,30,30,30]]+[
            rng.choices([2]+list(range(5,50,5)),k=10) for _ in range(40)]:
        inst=Instance(tuple(c))
        assert run(inst,width,mods,pressure)[1]>=solve_exact(inst)[0]
    for dataset in ['sample_data','santas_list_capacities']:
        c=load_instance('data/'+dataset+'.json').capacities
        for n in sorted({min(len(c),k) for k in (1000,10000,len(c))}):
            inst=Instance(c[:n])
            start=perf_counter()
            groups,cost,gap=run(inst,width,mods,pressure)
            print(n,cost,gap,perf_counter()-start,flush=True)
            path=Path(f'solutions/experiments/lead/forecast_{n}_{width}_{mods}_{pressure}.json')
            path.write_text(json.dumps(groups,separators=(',',':'))+'\n')
            assert validate(inst,json.loads(path.read_text()))['total_cost_minutes']==cost
