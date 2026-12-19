import subprocess,random,time,sys,json
from problem import Instance,load_instance
from solvers.exact_small import solve_exact
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from benchmarks.run_benchmarks import digest
from pathlib import Path

def bound(inst,width):
    assert inst.W==100 and inst.L==3 and min(inst.capacities)>0
    gain=int(subprocess.check_output(['/tmp/santai-jump',str(width)],input=' '.join(map(str,inst.capacities)),text=True))
    return suffix_weight_bound(inst)+gain

if __name__=='__main__':
    width=int(sys.argv[1])
    rng=random.Random(833)
    for seq in [[51]*11,[2]*10,[100]*8,[45]*10]+[rng.choices(range(1,101),k=10) for _ in range(100)]:
        inst=Instance(tuple(seq))
        cost,g=solve_exact(inst)
        assert validate(inst,g)['total_cost_minutes']==cost
        assert suffix_weight_bound(inst)<=bound(inst,rng.choice([1,2,width]))<=cost
    for row in json.loads(Path('benchmarks/results.json').read_text())['runs']:
        if row['solver']!='first_fit':continue
        path=Path('data')/row['dataset']
        assert digest(path)==row['dataset_sha256']
        n=row['prefix_length']
        inst=Instance(load_instance(path).capacities[:n])
        start=time.perf_counter()
        result=bound(inst,width)
        assert row['lower_bound_minutes']<=result<=row['total_cost_minutes']
        print(n,width,result,result-row['lower_bound_minutes'],time.perf_counter()-start,flush=True)
