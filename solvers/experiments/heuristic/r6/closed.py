from solvers.experiments.heuristic.run import solve
from pathlib import Path
from time import perf_counter
import subprocess,json,random,sys
from problem import Instance,load_instance
from validation.validate import validate
from solvers.exact_small import solve_exact
from solvers.experiments.exact.interval import path,encode
from benchmarks.run_benchmarks import digest

root=Path("solutions/experiments/heuristic/r6")
def search(c,l,h,width,up):
    chunks={i:[i] for i in range(l,h)}
    twos=[i for i in range(h-1,l-1,-1) if c[i]==2]
    assert len(twos)%5==0 and sum(c[l:h])%100==0
    for j in range(0,len(twos),5):
        chunks[twos[j]]=twos[j:j+5]
        for i in twos[j+1:j+5]:chunks[i]=[]
    weights=[sum(c[i] for i in g)//5 for g in chunks.values()]
    data=' '.join(map(str,[len(weights),*weights]))
    result=subprocess.check_output([root/'closed',str(width),str(up)],input=data,text=True).split()
    if result==['FAIL']:return None
    loss,*actions=map(int,result)
    slots=[[] for _ in range(21)]
    groups=[]
    for i in (range(l,h) if up else range(h-1,l-1,-1)):
        r=actions[i-l]
        if not r:continue
        if r==20:
            g=[];groups.append(g)
        else:g=slots[r].pop()
        g.extend(chunks[i])
        slots[r-weights[i-l]].append(g)
    assert sorted(i for g in groups for i in g)==list(range(l,h))
    assert all(sum(c[i] for i in g)==100 for g in groups)
    weight=0;lb=3*(sum(weights)//20)
    for x in reversed(weights):
        weight+=x;lb+=(weight+19)//20
    assert sum(max(g)+4 for g in groups)==lb+loss+l*len(groups)
    return groups

def score(g):return sum(max(a)+4 for a in g)

def main(up):
    r=random.Random(614)
    for j in range(32):
        c=([45,45,2,2,2,2,2] if j%2 else [25,30,45])+[35,20,45]
        r.shuffle(c)
        inst=Instance(tuple(c))
        out=search(c,0,len(c),256,up)
        assert validate(inst,out)['total_cost_minutes']>=solve_exact(inst)[0]
    print('32 oracle checks',flush=True)
    for n in (100,1000,10000,300000):
        data=Path('data/sample_data.json' if n==100 else 'data/santas_list_capacities.json')
        inst=Instance(load_instance(data).capacities[:n])
        p=Path('solutions/santas_list_capacities_round5.json') if n==300000 else None
        g=json.loads(p.read_text()) if n==300000 else solve(inst);start=perf_counter()
        v=validate(inst,g)
        s=path(inst.capacities[::-1],encode(inst,g))[::-1]
        cuts=[i for i in range(n+1) if not s[i]]
        windows=[(202208,202753),(106314,107624),(140108,140434)] if n==300000 else list(zip(cuts,cuts[1:]))[::3][:3]
        for l,h in windows:
            if up:
                l=max([i for i in cuts if i<l],default=l)
                h=min([i for i in cuts if i>h],default=h)
            assert not s[l] and not s[h]
            old=[a for a in g if l<=max(a)<h]
            candidate=search(inst.capacities,l,h,8192,up)
            if candidate is None:print('no completion',l,h);continue
            t=[a for a in g if not l<=max(a)<h]+candidate
            validate(inst,t)
            new=path(inst.capacities[::-1],encode(inst,t))[::-1]
            print('window',l,h,'gain',score(old)-score(candidate),'different cuts',sum(s[i]!=new[i] for i in range(l,h)),flush=True)
            if score(t)<score(g):g=t
        dest=root/f'{n}_{up}.json';dest.write_text(json.dumps(g,separators=(',',':'))+'\n')
        print(n,digest(data),v['total_cost_minutes'],validate(inst,json.loads(dest.read_text()))['total_cost_minutes'],perf_counter()-start,flush=True)

if __name__=='__main__':main(int(sys.argv[1]))
