"""Replay the round-four path choices, without changing official files."""
import json
from pathlib import Path
from time import perf_counter
from benchmarks.run_benchmarks import digest
from problem import load_instance
from validation.validate import validate
from solvers.experiments.lead.splice import splice

def main():
    root=Path('solutions')
    data=Path('data/santas_list_capacities.json')
    inst=load_instance(data)
    meta=json.loads(Path('research/lead/nick.json').read_text())
    assert digest(data)==meta['dataset_sha256']
    paths=[root/'nick_twyman_solution.json',root/'santas_list_capacities_splice.json']
    assert digest(paths[0])==meta['solution_sha256']
    inputs=['scarce_300000_256_70','wide_300000_320_170','wide_300000_336_45',
            'guided_300000_320_100','guided_300000_336_220']
    paths.extend(root/'experiments/heuristic'/f'{f}.json' for f in inputs)
    start=perf_counter()
    def read_paths():
        for path in paths:
            groups=json.loads(path.read_text())
            print(path,digest(path),validate(inst,groups)['total_cost_minutes'])
            yield groups
    groups=splice(inst,read_paths())
    dest=root/'experiments/lead/round4.json'
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(json.dumps(groups,separators=(',',':'))+'\n')
    print(dest,digest(dest),validate(inst,json.loads(dest.read_text())),perf_counter()-start)

if __name__=='__main__':
    main()
