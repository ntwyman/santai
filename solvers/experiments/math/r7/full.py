from .run import cpu, load_instance, subprocess
from time import perf_counter
data = load_instance('data/santas_list_capacities.json').capacities
for n in [1000,10000,300000]:
    for spec in ['base 2048 2','levels 2048 4 4']:
        if n==300000 and spec.startswith('base'):
            continue
        feed = ' '.join(map(str,[n,*data[:n]]))
        start, t = cpu(), perf_counter()
        value = int(subprocess.check_output(('/tmp/r7'+spec).split(), input=feed,text=True))
        print(n,spec,value,round(cpu()-start,3),round(perf_counter()-t,3),flush=True)
