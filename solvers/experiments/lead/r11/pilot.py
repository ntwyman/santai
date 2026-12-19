import sys
matched="--matched" in sys.argv
from itertools import product
from pathlib import Path
import subprocess,json,tempfile,resource
from problem import Instance
from solvers.exact_small import solve_exact

def data(a):
    return ' '.join(map(str,a))

with tempfile.TemporaryDirectory() as tmp:
    env=tmp+'/env'
    ref=tmp+'/ref'
    for src,exe in [(Path(__file__).with_name('envelope.cpp'),env),('solvers/experiments/math/r7/levels.cpp',ref)]:
        subprocess.run(['clang++','-O3','-std=c++17',src,'-o',exe],check=True)
    p=subprocess.Popen([env],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def pilot(a,k,h=4):
        print(len(a),k,h,data(a),file=p.stdin,flush=True)
        v,t=p.stdout.readline().split()
        return int(v),float(t)
    for a in product((2,35,40,45),repeat=6):
        opt=solve_exact(Instance(a))[0]
        assert pilot(a,10000,7)[0]==opt
        for k,h in [(1,1),(2,2),(1,4),(8,4)]:
            assert pilot(a,k,h)[0]<=opt
    print('4096 subset optima passed',flush=True)
    def cpu():
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime+r.ru_stime
    def test(name,a,k,opt):
        t=cpu()
        r=int(subprocess.check_output([ref,str(k),'4','4'],input=f'{len(a)} {data(a)}',text=True))
        dt=cpu()-t
        width=(256 if k==2048 else 56) if matched else min(k,128)
        v,t=pilot(a,width)
        assert max(r,v)<=opt
        print(name,k,r,round(dt,5),width,v,t,flush=True)
    for f in sorted(Path('research/lead/santa_v14').glob('*.json')):
        for row in json.loads(f.read_text()):
            if row.get('id') in ('s23-0','s29-10') or row.get('houses_range',[0])[0]==167911:
                test(row.get('id','block'),row['weights'],2048,row.get('opt',row.get('opt_local')))
    for i,row in enumerate(json.load(open('research/exact/r9/cases.json'))):
        if not matched: test('r9-'+str(i),row['a'],row['k'],row['opt'])
    a=json.load(open('data/santas_list_capacities.json'))['input']['capacities']
    for n in (1000,4000,10000):
        test(n,a[:n],512,float('inf'))
    p.stdin.close()
    assert p.wait()==0
