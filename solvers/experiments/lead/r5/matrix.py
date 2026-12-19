"""Conditional block lower bounds. The four cells use actual endpoint classes."""
from .local import source
from pathlib import Path
from time import perf_counter
from random import Random
from problem import Instance
from solvers.exact_small import solve_exact
import subprocess

def matrices(inst,parts,k,d):
    n=len(inst.capacities)
    aligned={n}
    wt=0
    for i in reversed(range(n)):
        wt+=inst.capacities[i]
        if not wt%inst.W: aligned.add(i)
    assert all(h in aligned and 0<=l<h<=n for h,l,_ in parts)
    args=(n,inst.W,inst.L,len(parts),*inst.capacities)
    data=' '.join(map(str,args))+'\n'+''.join(f'{h} {l} {v+10}\n' for h,l,v in parts)
    out=subprocess.check_output(['/tmp/santai-matrix',str(k),str(d)],text=True,input=data)
    rows=[tuple(map(int,line.split())) for line in out.splitlines()]
    assert [(h,l) for h,l,*_ in rows]==[(h,l) for h,l,v in parts]
    return rows

def test():
    rng=Random(125)
    for _ in range(100):
        w=rng.randrange(3,10)
        c=tuple(rng.randint(1,w) for _ in range(9))
        inst=Instance(c,w,rng.randrange(5))
        cuts=[h for h in range(len(c),0,-1) if sum(c[h:])%w==0]+[0]
        parts=[(h,l,100) for h,l in zip(cuts,cuts[1:])]
        rows=matrices(inst,parts,rng.choice([1,3,40]),3)
        # Exact unrestricted DP on the original suffix states for every pair.
        states={()}
        for h,l,*mat in rows:
            layers={(s,int(sum(s)//w>=2)):0 for s in states}
            for i in range(h-1,l-1,-1):
                nxt={}
                for (s,a),v in layers.items():
                    for r in set((*s,w)):
                        if r<c[i]: continue
                        t=list(s)
                        if r!=w:t.remove(r)
                        if r>c[i]:t.append(r-c[i])
                        key=(tuple(sorted(t)),a)
                        nxt[key]=min(nxt.get(key,10**9),v+sum(t)//w*(1+inst.L*(i==0)))
                layers=nxt
            for (s,a),v in layers.items():assert mat[2*a+int(sum(s)//w>=2)]<=v
            states={s for s,a in layers}
    print('100 conditional tests passed',flush=True)

if __name__=='__main__':
    test()
    inst,parts=source()
    start=perf_counter()
    rows=matrices(inst,parts,2048,3)
    print('seconds',perf_counter()-start,flush=True)
    Path('research/lead/r5/matrices.txt').write_text(''.join(' '.join(map(str,r))+'\n' for r in rows))
