"""Recompute the published certificate and exact sample result from disk."""
import json
from pathlib import Path
from random import Random
from benchmarks.run_benchmarks import digest
from problem import Instance, load_instance
from validation.validate import validate
from solvers.exact_small import solve_exact
from solvers.experiments.lead.combined import bound
from solvers.experiments.exact.dp import optimize

def verify(meta):
    assert meta['bound_method']=='solvers.experiments.lead.combined.bound'
    assert meta['bound_mode']==0 and meta['bound_depth']==3
    data = Path('data') / meta['dataset']
    candidate = Path(meta['solution_file'])
    assert digest(data) == meta['dataset_sha256']
    assert digest(candidate) == meta['solution_sha256']
    inst = load_instance(data)
    groups = json.loads(candidate.read_text())
    assert type(groups) is list
    score = validate(inst, groups)
    assert all(meta[k] == v for k,v in score.items())
    sample = load_instance('data/sample_data.json')
    exact,_,_ = optimize(sample)
    for partition in (exact, json.loads(Path('solutions/sample_data_exact.json').read_text())):
        assert validate(sample, partition)['total_cost_minutes'] == 941
    rng = Random(528)
    for _ in range(200):
        w = rng.randrange(1,22)
        case = Instance(tuple(rng.randrange(w+1) for _ in range(10)),w,rng.randrange(8))
        opt, part = solve_exact(case)
        assert validate(case,part)['total_cost_minutes'] == opt
        for cap in (1,2,meta['bound_cap']):
            assert bound(case,0,cap,3) <= opt
    lb = bound(inst,0,meta['bound_cap'],3)
    assert lb == meta['lower_bound_minutes']
    gap = 100*(score['total_cost_minutes']-lb)/lb
    assert gap == meta['gap_percent']
    print(score, lb, gap)

if __name__ == '__main__':
    import sys
    if '--round4' in sys.argv:
        verify(json.loads(Path('research/lead/round4.json').read_text()))
    else:
        from .r5.verify import main
        main()
