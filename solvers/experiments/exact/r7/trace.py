"""Trace the R6 relaxation on fixtures whose suffix optima are simultaneous."""
import json
import subprocess
from pathlib import Path
from problem import Instance
from validation.validate import validate
from solvers.exact_small import solve_exact
from .generate import cases


def optimum(a):
    groups = [[i] for i,x in enumerate(a) if x>50]
    assert groups[-1]==[len(a)-1]
    groups[-1].extend(i for i,x in enumerate(a) if x<=50)
    value = validate(Instance(tuple(a)),groups)['total_cost_minutes']
    if len(a)<=12:
        assert solve_exact(Instance(tuple(a)))[0]==value
    # Reserve pairs of twos in the final group. Each consumes five pounds.
    assert a[-1]+sum(x for x in a if 2<x<=50)+5*((a.count(2)+1)//2)<=100
    rows=[]
    n=s=w=r=clipped=0
    for i in reversed(range(len(a))):
        x=a[i]
        n+=x>50
        s+=x
        if x==2:
            w+=r==0
            r=1-r
        b=(s+99)//100
        clipped+=(b+min(3,n-b))*(1 if i else 4)
        rows.append([i,n-b,r,w])
    return value,clipped,rows


def relaxation(a,k):
    # State -> (prefix charge, least waste, cheapest history, path reservations)
    d={(0,0,()):(0,0,[],0)}
    s=b=0
    for i in reversed(range(len(a))):
        x=a[i]
        s+=x
        rise=(s+99)//100-b
        b+=rise
        layer={}

        def emit(e,r,slots,cost,waste,path,count,action):
            key=e,r,slots
            if key in layer:
                old=layer[key]
                waste=min(old[1],waste)
                if old[0]<=cost:
                    cost,_,path,count=old
                    action=None
            if action:
                path=path+[[i,e,r,count,waste,action]]
            # Finalize per-state shadow after all arrivals.
            layer[key]=cost,waste,path,count

        for (e,r,slots),(v,w,h,p) in d.items():
            opts=[(x//5,r)] if x!=2 else ([(0,r-1)] if r else [(1,1),(2,4)])
            for size,t in opts:
                delta=int(x==2 and size==1)
                def move(z,arr,action):
                    emit(z,t,arr,v+(b+z)*(1 if i else 4),w+delta,h,p+delta,action)
                if e==3:
                    move(3,(),'stay')
                    left=100*(b+2)-s-2*t-w-delta
                    if rise and left>=0:
                        move(2,(left//5,) if left>=5 else (),'exit')
                    continue
                z=e-rise
                if not size:
                    assert z>=0
                    move(z,slots,'use')
                    continue
                exact=size in slots
                for f in sorted(set(slots)):
                    if f<size or (exact and f!=size):
                        continue
                    arr=list(slots)
                    arr.remove(f)
                    if f>size:
                        arr.append(f-size)
                    move(z,tuple(sorted(arr)),'fit')
                if exact:
                    continue
                if z+1==3:
                    move(3,(),'enter')
                else:
                    arr=list(slots)+([20-size] if size<20 else [])
                    if len(arr)>10:
                        arr.sort()
                        arr=[arr[0]+arr[1]]+arr[2:]
                        move(z+1,tuple(sorted(arr)),'merge')
                    else:
                        move(z+1,tuple(sorted(arr)),'open')

        d={}
        for e in range(4):
            part={key:v for key,v in layer.items() if key[0]==e}
            if e<3 and len(part)>k:
                cut=sorted(v[0] for v in part.values())[k-1]
                lost={}
                for key,val in part.items():
                    if val[0]<cut:
                        d[key]=val
                    else:
                        lost.setdefault(key[1],[]).append(val)
                for r,values in lost.items():
                    v,_,h,p=min(values,key=lambda x:x[0])
                    w=min(x[1] for x in values)
                    left=(100*(b+e)-s-2*r-w)//5
                    assert left>=0
                    d[e,r,(left,) if left else ()]=v,w,h[:-1]+[h[-1][:5]+[h[-1][5]+'+pool']],p
            else:
                d.update(part)
        for _,w,h,_ in d.values():
            h[-1][4]=w
    score,_,path,_=min(d.values(),key=lambda x:x[0])
    ref=subprocess.check_output(['/tmp/ora7shadow',str(k),'2'],
                                input=' '.join(map(str,[len(a),*a])),text=True)
    assert score==int(ref)
    return score,path


if __name__=='__main__':
    folder=Path('research/exact/r7')
    assert list(cases())==json.loads((folder/'cases.json').read_text())
    out=[]
    for idx,row in enumerate(cases()):
        a=row['a']
        opt,clip,path=optimum(a)
        assert row['opt']==opt
        result=dict(opt=opt,clip=clip,path=path)
        for k in (512,4):
            v,h=relaxation(a,k)
            assert v<=clip<=opt
            result[str(k)]=dict(lb=v,path=h)
            print(idx,k,opt,clip,v,*[sum(t in r[-1] for r in h)
                    for t in ('enter','exit','stay','pool','merge')],*h[-1][3:5])
        out.append(result)
    (folder/'paths.json').write_text(json.dumps(out)+'\n')
