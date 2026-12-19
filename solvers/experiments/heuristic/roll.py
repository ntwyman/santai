"""Rolling two-group lookahead."""
from .run import (Path, perf_counter, json, random, digest, load_instance,
                  Instance, validate, suffix_weight_bound, solve_exact)


def fill(c, W, pending, extra):
    target = W - c[pending[0]]
    mask = (1 << (target+1))-1
    reachable = 1
    end = 1
    while end < len(pending) and not reachable >> target:
        reachable |= (reachable << c[pending[end]]) & mask
        end += 1
    need = reachable.bit_length()-1
    options = []
    for stop in (end, min(end+extra,len(pending))):
        suffix = [1] * stop
        bits = 1
        for k in range(stop-1,0,-1):
            suffix[k] = bits
            bits |= (bits << c[pending[k]]) & mask
        take = [0]
        left = need
        for k in range(1,stop):
            size = c[pending[k]]
            if size <= left and (suffix[k] >> (left-size)) & 1:
                take.append(k)
                left -= size
                if not left:
                    break
        if not options or options[0] != take:
            options.append(take)
        if not extra or end == len(pending):
            break
    return options


def solve(inst, penalty=50, depth=2):
    c, W = inst.capacities, inst.W
    groups = []
    pending = []
    next_index = len(c)-1
    while pending or next_index >= 0:
        stop = max(-1, next_index - 400 + len(pending))
        pending.extend(range(next_index,stop,-1))
        next_index = stop
        options = fill(c,W,pending,12)
        best = None
        for take in options:
            if len(options)==1:
                chosen = take
                break
            rest = pending.copy()
            choice = take
            value = 0
            removed = []
            for level in range(depth):
                for k in reversed(choice):
                    removed.append(rest.pop(k))
                if not rest:
                    break
                value += W*(rest[0]+1+inst.L)
                if level+1 < depth:
                    choice = fill(c,W,rest,0)[0]
            if rest:
                boundary = rest[0]
                value += penalty*sum(c[i]*(boundary-i) for i in removed if i < boundary)//100
            if best is None or value < best:
                best = value
                chosen = take
        groups.append([pending.pop(k) for k in reversed(chosen)])
    return groups

def test():
    r = random.Random(63)
    cases = [[2]*10,[0]*8,[100,0,99,1],[45,45,5,2,2,2,2,2,5]]
    cases.extend(r.choices([2,*range(5,50,5)],k=9) for _ in range(100))
    loss = []
    for c in cases:
        inst = Instance(tuple(c))
        optimum = solve_exact(inst)[0]
        cost = validate(inst,solve(inst))['total_cost_minutes']
        assert cost >= optimum
        loss.append(cost-optimum)
    print('exact matches',loss.count(0),len(loss),'worst loss',max(loss))


if __name__ == '__main__':
    test()
    dest = Path('solutions/experiments/heuristic')
    for path in sorted(Path('data').glob('*.json')):
        full = load_instance(path)
        print(path,digest(path))
        for n in sorted({min(k,len(full.capacities)) for k in (1000,10000,len(full.capacities))}):
            inst = Instance(full.capacities[:n], full.W, full.L)
            lb = suffix_weight_bound(inst)
            for w,depth in ((50,2),(100,2),(0,2),(100,3),(100,4)):
                start = perf_counter()
                g = solve(inst,w,depth)
                elapsed = perf_counter()-start
                score = validate(inst,g)
                tag = 'roll' if depth == 2 else f'roll{depth}'
                file = dest / f'{tag}_{n}_{w}.json'
                file.write_text(json.dumps(g,separators=(',',':'))+'\n')
                assert validate(inst,json.loads(file.read_text())) == score
                print(n,w,depth,score,lb,elapsed,digest(file),flush=True)
