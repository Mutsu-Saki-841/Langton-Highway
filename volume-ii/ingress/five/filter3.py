"""Filter third contacts of a first northward entry into a white half-plane.
Prior to the first visit we use the two-contact board. For a moving site
stop just *before* its first read on the minimal representative.
"""
from pathlib import Path
from collections import Counter, defaultdict
import gzip, sys, struct, hashlib, argparse
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'four'))
from arrange import table, binary
from first import need


def past(V, depth):
    visits = 0
    def undo(p, h, n):
        nonlocal visits
        if not n:
            return True
        visits += 1
        u = p-h
        if u.imag >= 0:
            return False
        if u in V:
            b = 1-V[u]
            V[u] = b
            accept = undo(u, h*(-1j if b else 1j), n-1)
            V[u] = 1-b
            return accept
        for b in [0,1]:
            V[u] = b
            accept = undo(u, h*(-1j if b else 1j), n-1)
            del V[u]
            if accept: return True
        return False
    return undo(0, 1j, depth), visits


def screened(depth):
    source = table()
    binary(source)
    labels = [list(map(int,row.split())) for row in (HERE.parent / 'four' / 'heads.txt').read_text().splitlines()]
    rows = [tuple(map(int,row.split())) for row in source.splitlines()]
    schedules = defaultdict(dict)
    times = defaultdict(list)
    stat = Counter()
    work = 0
    for ix,(g,m,k,x,y,u,v,a,b,c,r,s,n) in enumerate(rows):
        i,j,A,B,C,D = labels[g]
        need((A,B,C,D)==(r,s,x,y))
        # Third moves down if and only if its base point is negative.
        need(not a or ((v<0)==(a in (-1,2))))
        if v >= 0: continue
        key = complex(u,v)
        need(key not in schedules[g])
        schedules[g][key] = (ix,a)
    used = set()
    for g,todo in sorted(schedules.items()):
        i,j,x,y,u,v = labels[g]
        dot = {complex(x,y),complex(u,v)}
        V = {}
        p = 0; h = 1j; t = 0
        while todo:
            need(t < 800000)
            if p not in V:
                if p in todo:
                    ix,a = todo.pop(p)
                    need(t > j and p not in dot)
                    if not a: V[p] = 1
                    ok,count = past(V,depth)
                    work += count
                    stat[int(bool(a)),int(ok)] += 1
                    if ok:
                        used.add(ix)
                        times[g].append(t)
                V[p] = int(p in dot)
                if p in dot: need(t == (i if p==complex(x,y) else j))
            if p in dot: dot.remove(p); h *= 1j
            else: dot.add(p); h *= -1j
            p += h; t += 1
    files = [bytearray(),bytearray()]
    for ix in sorted(used):
        g,m,k,x,y,u,v,a,b,c,r,s,n = rows[ix]
        files[int(bool(a))].extend(struct.pack('<10h', x,y,u,v,a,b,c,r,s,0))
    print('history',depth,'trials',sorted(stat.items()),'reverse visits',work)
    print('by head',[(g,len(t),max(t)) for g,t in times.items()])
    for i,raw in enumerate(files):
        print('dimension', i, 'rows',len(raw)//20, 'sha256',hashlib.sha256(raw).hexdigest())
    return files


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--depth',type=int,default=39)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    need(39 <= a.depth <= 500)
    for d,raw in enumerate(screened(a.depth)):
        if a.output:
            a.output.mkdir(exist_ok=True,parents=True)
            (a.output/f'third{d}.bin').write_bytes(raw)
