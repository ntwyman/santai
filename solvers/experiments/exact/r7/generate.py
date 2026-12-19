import json, random
from pathlib import Path

def cases():
    rng = random.Random(7004)
    for j in range(12):
        # First items fit together in a mandatory large group, so they
        # cannot force extra openings or change any mandatory maximum.
        a = [2]*(j%5) + rng.choices([55,60,65,70,75], k=10+j)
        yield dict(a=a, opt=sum(i+4 for i,x in enumerate(a) if x>50))

    for j in range(6):
        a = [2]*8 + [10,15] + rng.choices([55,60,65,70,75,80,95],k=10+j)
        rng.shuffle(a)
        a.append(55)
        yield dict(a=a, opt=sum(i+4 for i,x in enumerate(a) if x>50))

if __name__ == '__main__':
    Path('research/exact/r7/cases.json').write_text(json.dumps(list(cases()))+'\n')
