"""Recheck the pinned santa transfer and local fixture plans, without solving."""
from pathlib import Path
import json
import subprocess
import sys

from problem import Instance, load_instance
from validation.validate import validate
from validation.lower_bound import suffix_weight_bound
from solvers.experiments.lead.r5.certify import check

BASE = 'f34703669f12d64955f05ce6fa08d53f8b15431a'
ORACLE = '95f26fcf61bfeea2c8f305f32b995314c32148e2'
ROOT = Path('research/lead/santa_v14')


def weights(text):
    return tuple(2 if c=='C' else 5*int(c) for c in text if not c.isspace())


def main(repo=None):
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    def source(revision, path):
        return subprocess.check_output(['git','-C',repo,'show',revision+':'+path])

    inst = load_instance('data/santas_list_capacities.json')
    old = check('research/lead/round7.json',inst)
    new = check('solutions/incumbent_metadata.json',inst)
    assert new['dataset_sha256']==old['dataset_sha256']
    assert new['lower_bound_minutes']==old['lower_bound_minutes']==10245617457
    assert new['total_cost_minutes']==old['total_cost_minutes']-2==10245623476
    assert 100*6019/new['lower_bound_minutes']==new['gap_percent']
    path = Path(new['solution_file'])
    if repo:
        assert source(BASE,'nick_twyman_solution.json')==path.read_bytes()
        assert weights(source(BASE,'docs/santas_list.txt').decode())==inst.capacities
    groups = json.loads(path.read_text())
    assert type(groups) is list
    assert sorted(i for g in groups for i in g)==list(range(300000))
    assert max(sum(inst.capacities[i] for i in g) for g in groups)==100
    assert sum(4+max(g) for g in groups)==new['total_cost_minutes']
    prior = json.loads(Path(old['solution_file']).read_text())
    before, after = (set(tuple(sorted(g)) for g in p) for p in (prior,groups))
    assert sorted(map(max,before-after))==[283782,283784]
    assert sorted(map(max,after-before))==[283780,283784]
    print('v14 validated',len(groups),'groups, gap',6019)
    owner = {i:g for g in groups for i in g}
    for blocks in (False,True):
        count = short = ties = 0
        for kind in (['v14-blocks'] if blocks else ['slices','slices-large']):
            path = ROOT/f'fixtures-{kind}.json'
            if repo:
                assert source(ORACLE,'tools/lb/'+path.name)==path.read_bytes()
            for row in json.loads(path.read_text()):
                if blocks:
                    lo,hi = row['houses_range']
                    plan,opt = row['plan_local'],row['opt_local']
                    actual = {tuple(owner[i]) for i in range(lo,hi+1)}
                    assert all(lo<=min(g)<=max(g)<=hi for g in actual)
                    assert sum(4+max(g)-lo for g in actual)==opt
                else:
                    lo,hi = map(int,row['alphabet'].removeprefix('slice ').split('-'))
                    plan,opt = row['plan'],row['opt']
                a = tuple(row['weights'])
                assert a==weights(row['houses'])==inst.capacities[lo:hi+1]
                local = Instance(a)
                assert validate(local,plan)['total_cost_minutes']==opt
                assert suffix_weight_bound(local)<=row['levels_K2048_44']<=opt
                if not blocks:
                    maxima = {max(g) for g in plan}
                    mass = trips = 0
                    for i in reversed(range(len(a))):
                        mass += a[i]
                        trips += i in maxima
                        assert row['excess'][i]==trips-(mass+99)//100
                count += 1
                short += opt-row['levels_K2048_44']
                ties += opt==row['levels_K2048_44']
        print('blocks' if blocks else 'slices', count, 'reported ties',ties,'shortfall',short)
        assert (count,ties,short)==((21,0,82) if blocks else (52,50,3))


if __name__=='__main__':
    main(*sys.argv[1:])
