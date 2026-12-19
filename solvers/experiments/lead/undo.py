from pathlib import Path
from time import perf_counter
import json, subprocess, sys
from problem import load_instance, Instance
from validation.validate import validate
from solvers.exact_small import solve_exact
from solvers.experiments.lead.splice import actions, splice
from solvers.greedy import solve

def improve(inst, groups, width, penalty):
    c=inst.capacities
    assert inst.W==100 and inst.L==3 and min(c)>0
    residuals=sorted((100-sum(c[i] for i in g) for g in groups),reverse=True)
    residuals=list(filter(bool,residuals))
    ref=actions(inst,groups)
    args=[len(c),len(residuals),*residuals]
    data=' '.join(map(str,args))+'\n'+''.join(f'{x} {r}\n' for x,r in zip(c,ref))
    out=subprocess.check_output(['/tmp/santai-undo',str(width),str(penalty)],input=data,text=True)
    cost,*moves=map(int,out.split())
    result=[]
    slots=[[] for _ in range(101)]
    for i,r in zip(reversed(range(len(c))),moves,strict=True):
        q=r+c[i]
        if q==100:
            group=[]
            result.append(group)
        else:
            group=slots[q].pop()
        group.append(i)
        if r: slots[r].append(group)
    assert validate(inst,result)['total_cost_minutes']==cost<=validate(inst,groups)['total_cost_minutes']
    return result

if __name__=='__main__':
    width,penalty=map(int,sys.argv[1:3])
    for n in range(1,13):
        inst=Instance(tuple(([45,45,10,5,2,30]*2)[:n]))
        opt,exact=solve_exact(inst)
        assert validate(inst,improve(inst,exact,width,penalty))['total_cost_minutes']==opt
    for n in (100,1000,10000,300000):
        data='sample_data' if n==100 else 'santas_list_capacities'
        inst=Instance(load_instance(f'data/{data}.json').capacities[:n])
        if n==300000:
            paths=['solutions/nick_twyman_solution.json','solutions/santas_list_capacities_splice.json',*sys.argv[3:]]
            groups=splice(inst,(json.loads(Path(p).read_text()) for p in paths))
        else:
            groups=json.loads(Path(f'solutions/experiments/lead/splice_{n}_10.json').read_text())
        start=perf_counter()
        print(n,'input',validate(inst,groups)['total_cost_minutes'],flush=True)
        dest=Path(f'solutions/experiments/lead/undo_{n}_{width}_{penalty}.json')
        dest.write_text(json.dumps(improve(inst,groups,width,penalty),separators=(',',':'))+'\n')
        print(n,validate(inst,json.loads(dest.read_text())),perf_counter()-start,flush=True)
