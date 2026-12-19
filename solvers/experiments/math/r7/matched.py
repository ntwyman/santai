"""Fixed CPU budgets on all 18 cases. Repetition measures startup-inclusive cost."""
from .run import cpu, json, subprocess, sys
import os
cases = json.load(open(sys.argv[1]))
for spec in ('base 512 2', 'levels 512 3 3', 'levels 512 4 3','levels 512 4 4','levels 512 5 4','levels 512 5 5'):
    start = cpu()
    count = 0
    values, pools = [], []
    while cpu()-start < 0.5:
        case = cases[count%len(cases)]
        a = case['a']
        data = ' '.join(map(str,[len(a),*a]))
        proc = subprocess.run(('/tmp/r7'+spec).split(),input=data,text=True,
                                             env=dict(os.environ,R7_POOL='1'), capture_output=True,check=True)
        value = int(proc.stdout)
        assert value <= case['opt']
        if count < len(cases):
            values.append(value)
            pools.append(proc.stderr.count("P"))
        else:
            assert value == values[count%len(cases)]
        count += 1
    assert len(values) == len(cases)
    print(spec, count, round(cpu()-start,4), values,pools,flush=True)
