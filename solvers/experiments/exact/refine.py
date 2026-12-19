"""Recursively split unresolved high-budget neighborhoods."""
from .interval import path,encode,run
from benchmarks.run_benchmarks import Instance, digest, load_instance, solve, validate
from pathlib import Path
from time import perf_counter
import json


def refine(inst,g,span,budget):
    s=path(inst.capacities[::-1],encode(inst,g))
    n=len(inst.capacities)
    cuts=[0]
    while cuts[-1]+span+40<n:
        l=cuts[-1]+span
        cuts.append(min(range(l,l+40),key=lambda j:(len(s[j]),sum(s[j]),j)))
    cuts.append(n)
    windows=list(zip(cuts,cuts[1:]))
    rows=[]
    while windows:
        g,stats=run(inst,g,windows,budget)
        rows.extend(stats)
        windows=[]
        for l,h,abort,_,_ in stats:
            if abort:
                assert h-l>1
                m=max(1,(h-l)//3)
                t=min(range(l+m,h-m+1),key=lambda j:(len(s[j]),sum(s[j]),abs(l+h-2*j)))
                windows.extend([(l,t),(t,h)])
        print('remaining',len(windows),flush=True)
    return g,rows


if __name__=='__main__':
    for n in [100,1000,10000,300000]:
        src=Path('data/sample_data.json' if n==100 else 'data/santas_list_capacities.json')
        inst=Instance(load_instance(src).capacities[:n])
        g=json.loads(Path('solutions/santas_list_capacities_round4.json').read_text()) if n==300000 else solve(inst,'first_fit')
        t=perf_counter()
        groups,rows=refine(inst,g,64,32000)
        elapsed=perf_counter()-t
        dest=Path(f'solutions/experiments/exact/refine_{n}.json')
        dest.write_text(json.dumps(groups,separators=(',',':'))+'\n')
        score=validate(inst,json.loads(dest.read_text()))['total_cost_minutes']
        print(n,digest(src),score,len(rows),sum(r[2] for r in rows),sum(r[3] for r in rows),sum(r[4] for r in rows),round(elapsed,3),digest(dest),flush=True)
        if n==300000:
            Path('research/exact/refine_rows.txt').write_text(''.join(' '.join(map(str,r))+'\n' for r in rows))
