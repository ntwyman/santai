"""Conditional interval prices for unrestricted reservation paths."""
from pathlib import Path
from random import Random
from time import perf_counter
from resource import getrusage, RUSAGE_CHILDREN
import json, subprocess
from benchmarks.run_benchmarks import digest
from problem import Instance, load_instance
from validation.validate import validate
from solvers.exact_small import solve_exact
from validation.lower_bound import suffix_weight_bound

INF=10**9

def matrices(c,pairs,k):
    req=' '.join(map(str,(len(c),*c)))+'\n'
    req+=''.join(f'{l} {h} {a}\n' for l,h in pairs for a in range(20))
    out=subprocess.check_output(['./price',str(k)],input=req,text=True)
    rows=[list(map(int,r.split())) for r in out.splitlines()]
    assert len(rows)==20*len(pairs) and all(len(r)==20 for r in rows)
    return [rows[i:i+20] for i in range(0,len(rows),20)]

def test():
    rng=Random(645)
    for c in [[2]*8,[95,2,95,2,100,2,2,2],[45]*8]+[
            rng.choices([2]*6+[5,10,35,45,50,60,95,100],k=8) for _ in range(80)]:
        n=len(c)
        l,h=rng.randrange(0,4),rng.randrange(4,9)
        mat,whole=matrices(c,[(l,h),(0,n)],rng.choice([1,2,16]))
        dp={((),0,0):(0,0)}
        mass=0
        for i in range(n-1,-1,-1):
            mass+=c[i]
            count=(mass+99)//100
            nxt={}
            for (slots,r,a),(v,t) in dp.items():
                options=[(c[i],r)] if c[i]!=2 else ([(0,r-1)] if r else [(5,1),(10,4)])
                for weight,credit in options:
                    for j in ([None] if not weight else list(range(len(slots)+1))):
                        s=list(slots)
                        if j is not None:
                            if j==len(s):s.append(100)
                            if s[j]<weight:continue
                            s[j]-=weight
                        e=len(s)-count
                        charge=e*(1 if i else 4)
                        b=min(3,e)*5+credit
                        key=tuple(sorted(s)),credit,b if i==h else a
                        value=(v+charge,t+charge*(l<=i<h))
                        if i==l:assert mat[a][b]<=value[1]
                        old=nxt.get(key,(INF,INF))
                        nxt[key]=(min(old[0],value[0]),min(old[1],value[1]))
            dp=nxt
        inst=Instance(tuple(c))
        opt,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==opt
        assert min(whole[0])<=opt-suffix_weight_bound(inst)==min(v for v,t in dp.values())
    print('83 oracle and conditional checks passed',flush=True)

def pilot():
    src=Path('data/santas_list_capacities.json')
    inst=load_instance(src)
    g=json.loads(Path('solutions/santas_list_capacities_round5.json').read_text())
    print(digest(src),validate(inst,g),flush=True)
    tops=set(map(max,g))
    s=0
    loss=[]
    for i in reversed(range(len(inst.capacities))):
        s+=100*(i in tops)-inst.capacities[i]
        loss.append(s//100*(4 if i==0 else 1))
    loss.reverse()
    out={}
    for l,h in [(202208,202753),(106314,107624),(140108,140434)]:
        m=(l+h)//2
        t=perf_counter()
        cpu=getrusage(RUSAGE_CHILDREN).ru_utime
        whole,right,left=matrices(inst.capacities,[(l,h),(m,h),(l,m)],2048)
        joined=[[min(INF,min(right[a][z]+left[z][b] for z in range(20))) for b in range(20)] for a in range(20)]
        joint=[[max(whole[a][b],joined[a][b]) for b in range(20)] for a in range(20)]
        floor=lambda matrix:min(map(min,matrix))
        print(l,m,h,sum(loss[l:h]),floor(whole),floor(right)+floor(left),floor(joined),floor(joint),
              sum(joined[a][b]>whole[a][b] and joined[a][b]<INF for a in range(20) for b in range(20)),
              round(perf_counter()-t,2),round(getrusage(RUSAGE_CHILDREN).ru_utime-cpu,2),flush=True)
        assert floor(joint)<=sum(loss[l:h])
        out[str(l)]=dict(lo=l,mid=m,hi=h,whole=whole,right=right,left=left)
    Path('research/exact/r6/prices.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    test()
    pilot()
