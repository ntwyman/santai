"""Descending-time interval optimization with fixed residual multisets."""
from pathlib import Path
from time import perf_counter
import json
import random
import subprocess
import sys
from benchmarks.run_benchmarks import Instance, digest, load_instance, solve, validate
from solvers.exact_small import solve_exact


def encode(inst, groups):
    assert inst.W == 100 and min(inst.capacities)>0
    validate(inst,groups)
    a=[0]*len(inst.capacities)
    for g in groups:
        r=100
        for i in sorted(g,reverse=True):
            a[i]=r
            r-=inst.capacities[i]
    return a[::-1]


def decode(inst,a):
    groups=[]
    bins=[[] for _ in range(101)]
    for i,r in enumerate(a):
        j=len(a)-i-1
        if r==100:
            g=[]
            groups.append(g)
        else:
            g=bins[r].pop()
        g.append(j)
        bins[r-inst.capacities[j]].append(g)
    return groups


def path(c,a):
    states=[()]
    for x,r in zip(c,a):
        s=list(states[-1])
        if r<100:
            s.remove(r)
        if r>x:
            s.append(r-x)
        states.append(tuple(sorted(s)))
    return states


def run(inst,g,windows,budget):
    c=inst.capacities[::-1]
    a=encode(inst,g)
    data=[len(a),len(windows),budget,*c,*a]
    for l,h in windows:
        data.extend([l,h])
    out=subprocess.check_output(['/tmp/santai-interval'],input=' '.join(map(str,data)),text=True).splitlines()
    rows=[list(map(int,row.split())) for row in out[:-1]]
    new=list(map(int,out[-1].split()))
    oldpath,newpath=path(c,a),path(c,new)
    assert len(rows)==len(windows) and len(new)==len(a)
    for (l,h),row in zip(windows,rows):
        assert row[:2]==[l,h] and oldpath[l]==newpath[l] and oldpath[h]==newpath[h]
    groups=decode(inst,new)
    assert validate(inst,g)['total_cost_minutes']-validate(inst,groups)['total_cost_minutes']==sum(r[4] for r in rows)
    return groups,rows


def test():
    rng=random.Random(989)
    for i in range(160):
        n=rng.randint(3,11)
        c=tuple(rng.choices([2,5,10,15,20,25,30,35,40,45,100] if i%2 else list(range(1,101)),k=n))
        inst=Instance(c[::-1])
        g=solve(inst,'first_fit')
        a=encode(inst,g)
        p=path(c,a)
        l=rng.randrange(n//2)
        h=rng.randint(n//2+1,n)
        def brute(j,s):
            if j==h:
                return 0 if s==p[h] else 10**6
            return min((n+3-j)*(r==100)+brute(j+1,path([c[j]],[r])[-1] if not s else advance(s,r,c[j]))
                       for r in (*s,100) if r>=c[j])
        def advance(s,r,x):
            t=list(s)
            if r<100:
                t.remove(r)
            if r>x:
                t.append(r-x)
            return tuple(sorted(t))
        groups,rows=run(inst,g,[(l,h)],100000)
        assert not rows[0][2]
        assert rows[0][4]==sum(n+3-j for j in range(l,h) if a[j]==100)-brute(l,p[l])
        assert validate(inst,groups)['total_cost_minutes']>=solve_exact(inst)[0]
    print('oracle passed',flush=True)


def benchmark(threshold,budget,span):
    for n in [100,1000,10000,300000]:
        src=Path('data/sample_data.json' if n==100 else 'data/santas_list_capacities.json')
        inst=Instance(load_instance(src).capacities[:n])
        g=json.loads(Path('solutions/santas_list_capacities_round4.json').read_text()) if n==300000 else solve(inst,'first_fit')
        t=perf_counter()
        s=path(inst.capacities[::-1],encode(inst,g))
        cuts=[0]
        for j in range(1,n):
            if sum(s[j])<threshold and j-cuts[-1]>=span:
                cuts.append(j)
        cuts.append(n)
        groups,rows=run(inst,g,list(zip(cuts,cuts[1:])),budget)
        elapsed=perf_counter()-t
        dest=Path(f'solutions/experiments/exact/interval_{n}_{threshold}_{budget}_{span}.json')
        dest.write_text(json.dumps(groups,separators=(',',':'))+'\n')
        score=validate(inst,json.loads(dest.read_text()))['total_cost_minutes']
        print(n,digest(src),score,len(rows),sum(r[2] for r in rows),sum(r[3] for r in rows),sum(r[4] for r in rows),round(elapsed,3),digest(dest),flush=True)
        if n==300000:
            Path(f'research/exact/interval_{threshold}_{budget}_{span}.txt').write_text(''.join(' '.join(map(str,r))+'\n' for r in rows))


if __name__=='__main__':
    test()
    benchmark(*map(int,sys.argv[1:]))
