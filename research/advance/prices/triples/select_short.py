"""Optional selection of the 918 witnesses from the larger discovery bank.

Inputs are the original 15-column discovery bank and its audit.cpp output.
No claim of the short-window theorem requires either discovery file.
"""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
import random
from short import RANGE,STEP,START,ROOT,bins


def need(ok,*why):
    if not ok:
        raise ArithmeticError(why or ("selection failed",))


def read(path):
    return [tuple(map(int,line.split())) for line in Path(path).read_text().splitlines()]


def choices(raw,prices):
    # The first missing two-site price in each class has to be attained,
    # and each row must keep the smallest common onset in this bank.
    required = {}
    for r in RANGE:
        step = STEP[r]
        two = bins(r)[2]
        first = {}
        for n in range(211,max(two)+step+2):
            if n not in two:
                first.setdefault(n%step,n)
        base = {}
        for p in prices:
            a = p[r-5]
            base[a%step] = min(a,base.get(a%step,a))
        cap = max(base.values())
        need(len(first) == len(base) == step and cap-step+1 == START[r])
        required[r] = {j:min(n,cap) for j,n in first.items()}
    groups = defaultdict(dict)
    for i,(a,v) in enumerate(zip(raw,prices)):
        g = v[5]%918
        if v[5] > required[10][g]:
            continue
        key = tuple((r,v[r-5]%mod) for r,mod in STEP.items()
                    if 6 <= r < 10 and v[r-5] <= required[r][v[r-5]%mod])
        rank = a[6],max(abs(x) for x in a[:6]),a
        if key not in groups[g] or rank < groups[g][key][0]:
            groups[g][key] = rank,i
    options = {g:[i for _,i in sorted(q.values())] for g,q in groups.items()}
    items = {i:key for opts in groups.values() for key,(_,i) in opts.items()}
    cover = defaultdict(list)
    owner = {}
    for g,opts in options.items():
        for i in opts:
            owner[i] = g
            for p in items[i]:
                cover[p].append(i)
    need(len(options) == 918 and len(cover) == 1810)
    return options,items,cover,owner


def select(raw,options,items,cover,owner):
    # The search uses a greedy initialization and exchanges within one
    # residue group at a time. Its success is verified independently.
    rng = random.Random(0)
    choice = [None]*918
    empty = set(cover)
    count = Counter()
    scale = {6:0.5,7:0.8,8:1.4,9:2.4}
    weight = {p:scale[p[0]]*(1+5/(2+len({owner[i] for i in cover[p]}))) for p in cover}
    def update(g,i):
        old = choice[g]
        if old is not None:
            for p in items[old]:
                count[p] -= 1
                if count[p] == 0:
                    empty.add(p)
        choice[g] = i
        for p in items[i]:
            count[p] += 1
            empty.discard(p)
    tabu = [0]*918
    for g in sorted(options,key=lambda g:len(options[g])+rng.random()):
        def score(i):
            gain = sum(weight[p] if count[p] == 0 else .06*weight[p]/count[p] for p in items[i])
            return gain-.000001*raw[i][6]+.2*rng.random()
        update(g,max(options[g],key=score))
    print("Initial uncovered constraints",len(empty))
    for t in range(1,12001):
        if not empty:
            break
        p = rng.choice(tuple(sorted(empty)))
        def cost(i):
            g = owner[i]
            a = items[choice[g]]
            b = items[i]
            gain = sum(weight[x]*.88 for x in b if count[x] == 0)
            loss = sum(weight[x] for x in a if count[x] == 1 and x not in b)
            return loss-gain+(2.8 if tabu[g]>t else 0)+rng.random()*.5+raw[i][6]*1e-6
        i = rng.choice(cover[p]) if rng.random() < .03 else min(cover[p],key=cost)
        g = owner[i]
        update(g,i)
        tabu[g] = t+3
    need(not empty and len(set(choice)) == 918)
    print("Exchanges",t-1,"remaining",len(empty))
    return choice


def run(data,profiles):
    raw = read(data)
    audit = read(profiles)
    need(len(raw) == len(audit) == 36906)
    for j,(v,row) in enumerate(zip(raw,audit)):
        need(v[6] == row[1] and row[0] == j)
    goal = choices(raw,[v[10:16] for v in audit])
    chosen = select(raw,*goal)
    rows = [(*raw[j],audit[j][2],*audit[j][11:16]) for j in chosen]
    blob = "".join(" ".join(map(str,row))+"\n" for row in rows).encode("ascii")
    need(blob == (ROOT/"short.txt").read_bytes(),"regeneration mismatch")
    print("PASS")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bank",type=Path)
    p.add_argument("profiles",type=Path)
    a = p.parse_args()
    run(a.bank,a.profiles)

