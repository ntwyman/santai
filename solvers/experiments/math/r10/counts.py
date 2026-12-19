"""Physical large-placement ceilings for W=100, L=3."""
from functools import lru_cache


def bound(a):
    states = {(0,0,0,0):0}
    mass = bins = 0
    for i in reversed(range(len(a))):
        x = a[i]
        assert x == 2 or x in range(5,46,5)
        mass += x
        new_bins = (mass+99)//100
        rise = new_bins-bins
        bins = new_bins
        after = {}
        for (e,u,v,w), cost in states.items():
            for opening in (0,1):
                f = e + opening - rise
                if f < 0:
                    continue
                slack = 100*(bins+f)-mass
                if f >= 4:
                    key = (4,0,0,0)
                    f = 4
                elif e == 4:
                    key = (3,slack//35,slack//40,slack//45)
                else:
                    if opening:
                        p,q,r = u+(100-x)//35,v+(100-x)//40,w+(100-x)//45
                    else:
                        p,q,r = u-x//35,v-x//40,w-x//45
                        if min(p,q,r)<0:
                            continue
                    key = (f,min(p,slack//35),min(q,slack//40),min(r,slack//45))
                score = cost + (bins+f)*(1 if i else 4)
                if key not in after or after[key]>score:
                    after[key] = score
        states = after
    return min(states.values())


def physical(a):
    @lru_cache(None)
    def visit(i, slots):
        if i<0:
            return 0
        x = a[i]
        value = i+4+visit(i-1,tuple(sorted(slots+(100-x,))))
        for j,room in enumerate(slots):
            if room>=x and (not j or slots[j-1]!=room):
                left = slots[:j]+slots[j+1:]+(room-x,)
                value = min(value,visit(i-1,tuple(sorted(left))))
        return value
    result = visit(len(a)-1,())
    visit.cache_clear()
    return result
