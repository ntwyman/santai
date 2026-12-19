"""Local ablation. Timings include child startup."""
import json,random,subprocess,sys
from time import perf_counter
from problem import load_instance,Instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from solvers.experiments.lead.r6.pilot import cpu

def run(a,k,look,log=True):
    cmd=['/tmp/math8base',str(k),'4','4'] if look<0 else ['/tmp/math8anchor',str(k),str(look)]
    feed=' '.join(map(str,[len(a),*a]))
    t,u=perf_counter(),cpu()
    row=list(map(int,subprocess.check_output(cmd,input=feed,text=True).split()))
    if log: print(len(a),k,look,*row,round(cpu()-u,4),round(perf_counter()-t,4),flush=True)
    return row[0]

def test(look):
    rng=random.Random(805)
    for _ in range(50):
        a=rng.choices([2]*10+list(range(5,101,5)),k=10)
        inst=Instance(tuple(a))
        opt,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==opt
        k=rng.choice([1,2,8])
        assert run(a,k,look,False)<=opt
        assert run(a,k,0,False)==run(a,k,-1,False)
    print('50 exact checks passed')
    for i,c in enumerate(json.load(open('research/exact/r7/cases.json'))):
        print('fixture',i,c['opt'])
        a=c['a']
        assert run(a,512,-1)==run(a,512,0)<=c['opt']
        assert run(a,512,look)<=c['opt']

if __name__=='__main__':
    look=int(sys.argv[1])
    if len(sys.argv)==2:
        test(look)
        sample=load_instance('data/sample_data.json').capacities
        assert run(sample,512,look)<=941
    data=load_instance('data/santas_list_capacities.json').capacities
    for spec in sys.argv[2:]:
        n,k,l=map(int,spec.split(','))
        run(data[:n],k,l)
