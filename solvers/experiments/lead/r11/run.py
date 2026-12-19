import sys
import json, subprocess, tempfile
from pathlib import Path
root=Path('research/lead/santa_v14')
cases=[]
for f in sorted(root.glob('*.json')):
    for row in json.loads(f.read_text()):
        if row.get('id') in ('s23-0','s29-10') or row.get('houses_range',[0])[0]==167911:
            cases.append(row)
with tempfile.TemporaryDirectory() as tmp:
    def build(name,src):
        subprocess.run(['clang++','-O3','-std=c++17',src,'-o',tmp+'/'+name],check=True)
    build('d',Path(__file__).with_name('event.cpp' if '--events' in sys.argv else 'diagnose.cpp'))
    build('r','solvers/experiments/math/r7/levels.cpp')
    for row in cases:
        a=row['weights']
        opt=row.get('opt',row.get('opt_local'))
        plan=row.get('plan',row.get('plan_local'))
        n=len(a)
        trace=[(i,sum(max(g)>=i for g in plan)-(sum(a[i:])+99)//100) for i in reversed(range(n))]
        data=' '.join(map(str,a))
        score=int(subprocess.check_output([tmp+'/r','2048','4','4'],input=f'{n} {data}',text=True))
        print(row.get('id','block'),opt,score,[(i,e) for i,e in trace if e],flush=True)
        out=subprocess.check_output([tmp+'/d'],input=f'{n} {opt} {data}',text=True)
        print('\n'.join(line.rstrip() for line in out.rstrip().splitlines()),flush=True)
        assert int(out.split()[1])==score
