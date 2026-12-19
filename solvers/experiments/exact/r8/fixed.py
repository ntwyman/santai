"""Threshold four. Freeze trim times, levels and inclusive charge cuts."""
import json, random, subprocess
from pathlib import Path
from problem import Instance
from solvers.exact_small import solve_exact
from ..r7.trace import optimum


def relaxation(a,k,schedule=None,anchor=False):
    # State -> (prefix charge, least waste, cheapest history, path reservations)
    cuts={}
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
                if e==4:
                    move(4,(),'stay')
                    left=100*(b+3)-s-2*t-w-delta
                    if rise and left>=0:
                        move(3,(left//5,) if left>=5 else (),'exit')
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
                if z+1==4:
                    move(4,(),'enter')
                else:
                    arr=list(slots)+([20-size] if size<20 else [])
                    if len(arr)>10:
                        arr.sort()
                        arr=[arr[0]+arr[1]]+arr[2:]
                        move(z+1,tuple(sorted(arr)),'merge')
                    else:
                        move(z+1,tuple(sorted(arr)),'open')

        d={}
        for e in range(5):
            part={key:v for key,v in layer.items() if key[0]==e}
            pos=(i,e)
            if schedule is None:
                if e<4 and len(part)>k:
                    cuts[pos]=sorted(v[0] for v in part.values())[k-1]
            elif pos in schedule:
                cuts[pos]=schedule[pos]
            if pos not in cuts:
                d.update(part)
                continue
            lost={}
            for key,val in part.items():
                if val[0]<cuts[pos]:
                    d[key]=val
                    continue
                keep=anchor is True or anchor==pos
                largest=max(key[2],default=0) if keep else 0
                lost.setdefault((key[1],largest),[]).append(val)
            for (r,largest),values in lost.items():
                v,_,h,p=min(values,key=lambda x:x[0])
                w=min(x[1] for x in values)
                left=(100*(b+e)-s-2*r-w)//5-largest
                assert left>=0
                key=e,r,tuple(sorted(x for x in [largest,left] if x))
                if key not in d or v<d[key][0]:
                    d[key]=v,w,h[:-1]+[h[-1][:5]+[h[-1][5]+'+pool']],p
        for _,w,h,_ in d.values():
            h[-1][4]=w
    score,_,path,_=min(d.values(),key=lambda x:x[0])
    return score,cuts,path


def trial(a,k,opt):
    base,cuts,path=relaxation(a,k)
    ref=int(subprocess.check_output(['/tmp/r8exact',str(k),'4','4'],
            input=' '.join(map(str,[len(a),*a])),text=True))
    assert base==ref==relaxation(a,k,cuts)[0]
    fixed=relaxation(a,k,cuts,True)[0]
    dynamic=relaxation(a,k,None,True)[0]
    assert max(base,fixed,dynamic)<=opt
    return base,cuts,path,fixed,dynamic


if __name__=='__main__':
    rng=random.Random(8005)
    for _ in range(40):
        a=rng.choices([2]*8+list(range(5,101,5)),k=10)
        trial(a,rng.choice([1,4,16]),solve_exact(Instance(tuple(a)))[0])
    print('40 tiny checks passed')
    cases=json.loads(Path('research/exact/r7/cases.json').read_text())
    for j,row in enumerate(cases):
        a=row['a']
        opt=optimum(a)[0]
        base,cuts,path,fixed,dynamic=trial(a,512,opt)
        print(j,opt,base,fixed,dynamic,len(cuts),[t[0] for t in path if 'pool' in t[-1]])
        if j==14:
            for pos,cut in cuts.items():
                print('event',pos,cut,relaxation(a,512,cuts,pos)[0])
    from time import process_time
    print('Variants of fixture 14')
    batch=[]
    for prefix in ([55,55,55],[70,70,70],[95,90,85],[90,75,55]):
        a=prefix+cases[14]['a'][3:]
        opt=optimum(a)[0]
        base,cuts,path,fixed,dynamic=trial(a,512,opt)
        batch.append((a,cuts))
        print(prefix,opt,base,fixed,dynamic)
    a=cases[14]['a']
    batch.append((a,relaxation(a,512)[1]))
    for mode in ('control','fixed','dynamic'):
        start=process_time()
        n=0
        while process_time()-start<1:
            a,cuts=batch[n%len(batch)]
            relaxation(a,512,None if mode=='dynamic' else cuts,mode!='control')
            n+=1
        print(mode,n,round(process_time()-start,3))
