import random,json
from pathlib import Path
from ..r8.fixed import relaxation
from problem import Instance
from validation.validate import validate

def oracle(a,h):
    heavy=[i for i in reversed(range(len(a))) if a[i]>=35]
    groups=[heavy[j:j+2] for j in range(0,len(heavy),2)]
    groups[0].extend(i for i,x in enumerate(a) if x==2)
    score=validate(Instance(tuple(a)),groups)['total_cost_minutes']
    s=n=v=0
    trace=[]
    for i in reversed(range(len(a))):
        s+=a[i]
        n+=a[i]>=35
        b=(s+99)//100
        e=(n+1)//2-b
        v+=(b+min(e,h))*(1 if i else 4)
        trace.append([i,e])
    assert score==sum(g[0]+4 for g in groups)
    return v,groups,trace

def cases():
    rng=random.Random(906)
    for n,k in [(8,2),(12,8),(16,32),(20,128),(24,512),(32,512),(40,512)]:
        for j in range(2):
            a=rng.choices([35,40,45],k=n-2)+[2]*(12*j)
            rng.shuffle(a)
            a=a+[35,35]
            opt=oracle(a,99)[0]
            lb=relaxation(a,k)[0]
            print(len(a),k,opt,lb,flush=True)
            if lb<opt:
                yield dict(a=a,k=k,opt=opt)

if __name__=='__main__':
    Path('research/exact/r9/cases.json').write_text(json.dumps(list(cases()))+'\n')
