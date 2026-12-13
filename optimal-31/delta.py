"""Compare the two published tables and check exactly which circles changed."""
from pathlib import Path
from runpy import run_path

here = Path(__file__).resolve().parent
near = run_path(str(here.parent/'length-31'/'run.py'))
exact = run_path(str(here.parent/'evidence-15-16'/'run.py'))
left, right = near['TREE'], exact['TREE']
check = exact['require']
memo = {}
M = (1<<30)-1


def different(h, a, b):
    if not h:
        return [0] if a != b else []
    key = (h,a,b)
    if key not in memo:
        memo[key] = [i*(1<<(h-1)) + x for i in (0,1)
                     for x in different(h-1,left[h][a][i],right[h][b][i])]
    return memo[key]


def orbit(x):
    for _ in range(31):
        yield x
        x = ((x&M)<<1) | (x>>30)


if __name__ == '__main__':
    changed = different(30,0,0)
    check(len(changed) == len(set(changed)) == 17000)
    affected = {min(orbit(u+(bit<<30))) for u in changed for bit in (0,1)}
    check(len(affected) == 14015)
    print('Changed masks',len(changed),'affected binary circles',len(affected))
    def cost(program, x):
        values = [program['offset'](y&M) for y in orbit(x)]
        # Left rotation follows the windows in reverse chronological order.
        jumps = [1+b-a for a,b in zip(values,values[-1:]+values[:-1])]
        check(min(jumps)>=0)
        return sum(d>0 for d in jumps)
    old = binary = dna = 0
    for x in affected:
        a,b = cost(near,x),cost(exact,x)
        check(a>=b and b==3)
        old += int(a>b)
        binary += a-b
        dna += (a-b)*sum(k**x.bit_count() for k in range(4))
    check((old,binary,dna)==(31,38,1696740))
    print('Corrected binary circles',old,'binary moves saved',binary,'DNA moves saved',dna)
