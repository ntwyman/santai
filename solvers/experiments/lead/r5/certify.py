"""Rebuild the two nested bounds and the relaxation diagnostics."""
import json
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from benchmarks.run_benchmarks import digest
from problem import load_instance
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from solvers.experiments.math.floors import focus,run

LOG=Path('research/lead/r5')

def check(path,inst):
    meta=json.loads(Path(path).read_text())
    assert digest(Path('data')/meta['dataset'])==meta['dataset_sha256']
    p=Path(meta['solution_file'])
    assert digest(p)==meta['solution_sha256']
    groups=json.loads(p.read_text())
    assert type(groups)==list
    score=validate(inst,groups)
    assert all(meta[k]==v for k,v in score.items())
    return meta

def certificate(inst,root,emit):
    k,d=2048,3
    t=perf_counter()
    trace=run(inst,'/tmp/santai-mfloors',k,d,'-',root/'base')
    assert int(trace.splitlines()[0])==10245612350
    # Fix the boost mask independently of ties in this compiler's traceback.
    reference=Path('research/math/trace.txt').read_text()
    assert trace.splitlines()[0]==reference.splitlines()[0]
    boost=focus(inst,reference,k)
    print('seven slots',sum(bool(x) for x in boost),'targeted',perf_counter()-t,flush=True)
    t=perf_counter()
    new=run(inst,'/tmp/santai-mwide',k,d,root/'base',root/'next',boost)
    print('twelve slots',new.splitlines()[0],Counter(int(s.split()[1]) for s in new.splitlines()[1:]),perf_counter()-t,flush=True)
    if emit:
        (LOG/'refined_trace.txt').write_text(new)
    a=list(map(int,(root/'base').read_text().split()))
    b=list(map(int,(root/'next').read_text().split()))
    assert len(a)==len(b)==4*len(inst.capacities)
    assert all(y>=x for x,y in zip(a,b))
    lb=int(new.splitlines()[0])
    assert lb==b[0]+suffix_weight_bound(inst)
    if emit:
        from .local import source
        _,parts=source()
        with (LOG/'cuts.txt').open('w') as f:
            for h,l,v in parts:
                print(l,*a[4*l:4*l+4],*b[4*l:4*l+4],file=f)
    return lb

if __name__=='__main__':
    inst=load_instance('data/santas_list_capacities.json')
    previous=check('research/lead/round4.json',inst)
    with TemporaryDirectory() as directory:
        lb=certificate(inst,Path(directory),'--record' in sys.argv)
    assert previous['lower_bound_minutes']<=lb<=previous['total_cost_minutes']
    if '--record' not in sys.argv:
        current=check('solutions/incumbent_metadata.json',inst)
        assert lb==10245612912 and lb<=current['lower_bound_minutes']
