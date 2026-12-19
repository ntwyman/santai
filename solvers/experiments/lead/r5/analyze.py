"""Combine conditional forward and backward bounds on original-index cuts."""
import csv
import json
from pathlib import Path
from .local import source
from solvers.experiments.exact.interval import encode,path
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound

folder=Path('research/lead/r5')
def read(name):
    return [tuple(map(int,r.split())) for r in (folder/name).read_text().splitlines()]

def trace(inst,filename):
    g=json.loads(Path(filename).read_text())
    validate(inst,g)
    return path(inst.capacities[::-1],encode(inst,g))[::-1]

def main():
    inst,parts=source()
    n=len(inst.capacities)
    old=trace(inst,'solutions/santas_list_capacities_round4.json')
    new=trace(inst,'solutions/santas_list_capacities_round5.json')
    def excess(i):
        return sum(new[i])//100*(1+inst.L*(i==0))
    leaves=sorted((n-h,n-l) for l,h,abort,_,gain in read('../../exact/refine_rows.txt') if not abort)
    assert leaves[0][0]==0 and leaves[-1][1]==n
    assert all(a[1]==b[0] for a,b in zip(leaves,leaves[1:]))
    changed=[l for l,h in leaves if old[l]!=new[l]]
    print('leaves, two nonempty, max length, changed cuts',len(leaves),
          sum(bool(old[h] and old[l]) for l,h in leaves),max(h-l for l,h in leaves),len(changed))
    start=0
    for i in range(n+1):
        if old[i]==new[i]:
            gain=sum((sum(old[j])//100-sum(new[j])//100)*(1+inst.L*(j==0)) for j in range(start,i))
            if gain:print('changed suffix indices [start,end), gain and crossed cuts',start,i,gain,[c for c in changed if start<=c<i])
            start=i+1
    floors={i:b for i,*b in read('cuts.txt')}
    rows=read('matrices.txt')
    assert [(h,l) for h,l,*_ in rows]==[(h,l) for h,l,v in parts]
    # A path attaining a given class has to obey every independent forward floor.
    inf=10**12
    f={n:[0,inf]}
    for h,l,*m in rows:
        f[l]=[max(floors[l][4+2*y],min(f[h][x]+m[2*x+y] for x in range(2))) for y in range(2)]
    b={0:[0,0]}
    for h,l,*m in reversed(rows):
        b[h]=[min(b[l][y]+m[2*x+y] for y in range(2)) for x in range(2)]
    events=read('refined_trace.txt')[1:]
    stats=[]
    for h,l,*m in rows:
        val=sum(excess(i) for i in range(l,h))
        x,y=int(sum(new[h])>=200),int(sum(new[l])>=200)
        assert m[2*x+y]<=val
        local=min(m)
        lower=min(f[h][a]+m[2*a+z]+b[l][z] for a in range(2) for z in range(2))
        count=[0]*4
        for i,t,_,_ in events:
            if l<=i<h:count[t-1]+=1
        stats.append((l,h,val,local,val-local,*f[h],*b[l],lower,*count))
    with (folder/'localization.csv').open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('lo hi incumbent_excess interval_lb possible_saving forward_low forward_high backward_low backward_high through_lb merges pools far_entries far_exits'.split())
        w.writerows(stats)
    vals=sorted(stats,key=lambda a:-a[4])
    print('forward, backward, base, excess, independent interval sum',f[0],b[n],suffix_weight_bound(inst),sum(a[2] for a in vals),sum(a[3] for a in vals))
    print('tight intervals',sum(a[4]==0 for a in vals),'of',len(vals))
    print('top ten',[(r[0],r[1],r[4]) for r in vals[:10]])
    print('top 100 room',sum(a[4] for a in vals[:100]),'total',sum(a[4] for a in vals))
    print('room in blocks with events',sum(a[4] for a in vals if sum(a[-4:])))
    print('through range',min(a[9] for a in vals),max(a[9] for a in vals))

if __name__=='__main__':
    main()
