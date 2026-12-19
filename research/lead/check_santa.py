"""Read-only comparison against santa's pinned v12 tag. Run as a module."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from problem import load_instance
from validation.validate import validate


def main(repo):
    def git(*args):
        return subprocess.check_output(['git', '-C', repo, *args])

    revision = git('rev-parse', 'baseline-v12^{commit}').decode().strip()
    if revision != '50ca55ae1530be246fea3cedead8f10c9baa93b8':
        raise ValueError('Unexpected baseline-v12 commit')
    inst = load_instance('data/santas_list_capacities.json')
    raw = git('show', revision + ':docs/santas_list.txt').decode()
    weights = tuple(2 if x == 'C' else 5 * int(x) for x in raw if not x.isspace())
    if weights != inst.capacities:
        raise ValueError('Canonical capacities differ')
    print('SHA-256 of one byte per capacity', sha256(bytes(weights)).hexdigest())
    baseline = json.loads(git('show', revision + ':nick_twyman_solution.json'))
    current = json.loads(Path('solutions/santas_list_capacities_round5.json').read_text())
    transfer = sorted((sorted(g, reverse=True) for g in current), key=max)
    print('santa baseline-v12', validate(inst, baseline))
    score = validate(inst, current)
    if validate(inst, transfer) != score:
        raise ValueError('Sorting changed score')
    print('santai Round 5', score)
    # Ticket 21 gives inclusive indices. Compare charges only at shared cuts.
    from solvers.experiments.exact.interval import path, encode
    previous = json.loads(git('show', 'baseline-v11:nick_twyman_solution.json'))
    r4 = json.loads(Path('solutions/santas_list_capacities_round4.json').read_text())
    for name, plan in [('v11', previous), ('v12', baseline), ('R4', r4), ('R5', current)]:
        validate(inst, plan)
        cuts = path(inst.capacities[::-1], encode(inst, plan))[::-1]
        if cuts[167911] or cuts[168014]:
            raise ValueError('Expected shared empty boundary states')
        excess = sum(sum(r) // inst.W for r in cuts[167911:168014])
        print(name, 'excess on [167911,168014)', excess)


if __name__ == '__main__':
    main(sys.argv[1])
