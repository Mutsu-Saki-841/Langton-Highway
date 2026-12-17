"""Literal finite checks for entry.md, empty.md and power.md.
Pure Python. These regression checks do not prove the asymptotic claims.
"""
from collections import Counter
from math import log
from random import Random

V = ((1,0),(0,-1),(-1,0),(0,1))
H = (1,3,9,23)
stats = Counter()


def check(p,msg):
    if not p:
        raise ValueError(msg)


def run(seed,head,N):
    ink = set(seed)
    pos = []
    x = y = 0
    for _ in range(N+1):
        bit = int((x,y) in ink)
        pos.append((x,y,head,bit))
        ink.symmetric_difference_update({(x,y)})
        head = (head+1-2*bit)%4
        dx,dy = V[head]
        x += dx
        y += dy
    return pos


def weight(d):
    if d == 0:
        return 7.0
    return 1/d + 8/(d*(1+log(d))) + 3/((d+1)*(1+log(d+1))**2)


def price(z):
    l = log(1+abs(z))
    return log(6)+l+2*log(1+l)


def same_future(pos,t,u,n):
    x,y = pos[t][:2]
    X,Y = pos[u][:2]
    check(t<u and x<X,'positive shift')
    for j in range(min(n,len(pos)-u)):
        a,b,h,c = pos[t+j]
        check((a+X-x,b+Y-y,h,c)==pos[u+j],(t,u,j,'failed shift'))
    stats['predictions'] += 1


def east_lists(pos,T):
    lines = {}
    exits = {}
    for t in range(T):
        x = pos[t][0]
        X = pos[t+1][0]
        if X-x == 1:
            lines.setdefault(x,[]).append(t+1)
        elif X-x == -1:
            exits.setdefault(X,[]).append(t+1)
    return lines,exits


def decode(pos,T,c,entries,outs):
    # t and u below are arrival times. Local depth 1 is column c+1.
    check(len(entries)==len(outs)+1,'crossing counts')
    a = pos[entries[0]][1]
    history = {k:[] for k in H}
    board = set()
    old_points = set()
    row = 0
    prev_exit = None
    symbols = []
    for i,t in enumerate(entries):
        check(pos[t][:3]==(c+1,pos[t][1],0),'heading')
        if i:
            z = pos[t][1]-pos[outs[i-1]][1]
            symbols.append(z)
            stats['reentries'] += 1
            g = [c-pos[k][0] for k in range(outs[i-1],t)
                 if pos[k+1][0] == pos[k][0]+1]
            check(len(g)>0 and min(g)==0 and g[-1]==0,'excursion')
            check(abs(z)<=2*len(g)-1 and price(z)<=sum(weight(d) for d in g)+1e-12,'charge')
            row = prev_exit + z
            for k in H:
                direct = any(x<=k and abs(y-row)<=k for x,y in old_points)
                # The ordinal refers to the first h columns only.
                j = next((j for j,b in enumerate(history[k]) if abs(b-row)<=k),None)
                check(direct==(j is not None),'address history')
                if j is not None:
                    shift = row - history[k][j]
                    decoded = history[k][j]+shift
                    check(abs(shift)<=k,'ordinal gap')
                    stats['short_codes'] += 1
                else:
                    decoded = prev_exit + z
                    check(abs(z)>k,'large gap')
                    stats['fresh_codes'] += 1
                check(decoded == pos[t][1]-a,'decoded row')
        check(row==pos[t][1]-a,'entry')
        # Compute the excursion using only its incoming row and the right board.
        x,y,d = 1,row,0
        finish = outs[i] if i < len(outs) else T
        for j in range(t,finish):
            bit = (x,y) in board
            check(x>0 and pos[j]==(x+c,y+a,d,int(bit)),'right trace')
            for k in H:
                if x<=k:
                    history[k].append(y)
            old_points.add((x,y))
            board.symmetric_difference_update({(x,y)})
            d = (d+(3 if bit else 1))%4
            dx,dy = V[d]
            x += dx
            y += dy
            stats['right_steps'] += 1
        if i<len(outs):
            prev_exit = y
            check(x==0 and d==2 and y+a==pos[finish][1],'exit')
        else:
            check(pos[T][:3]==(x+c,y+a,d),'final pose')
    stats['cut_replays'] += 1
    return tuple(symbols)


def finite_checks(pos,R):
    first = {}
    for t,(x,y,d,b) in enumerate(pos):
        if x>=0 and x not in first:
            first[x]=t
            if x==R:
                break
    R = min(R,max(first))
    if R<1:
        return
    stats['paths'] += 1
    T = first[R]
    entries,outs = east_lists(pos,T)
    records = {}
    for c in range(R):
        key = decode(pos,T,c,entries[c],outs.get(c,[]))
        u = entries[c][-1]
        if key in records:
            same_future(pos,records[key],u,600)
            stats['cut_collisions'] += 1
        records[key]=u
    # Every pair with matching finite seeds and enough room predicts a real tail.
    seeds = {}
    active = set()
    times = {first[q] for q in range(1,R)}
    for j in range(T-1,-1,-1):
        x,y,d,b = pos[j]
        if b:
            active.add((x,y))
        else:
            active.discard((x,y))
        if j not in times:
            continue
        check(d==0 and all(u<x for u,v in active),'record side')
        key = tuple(sorted((u-x,v-y) for u,v in active))
        if key in seeds:
            u=seeds[key]
            if R-pos[u][0]>=u-j:
                same_future(pos,j,u,1200)
                stats['power_collisions']+=1
        seeds[key]=j
    # Check the exact right-rectangle definition without prior entry lists.
    cells = set()
    events = {k: [] for k in H}
    for j in range(T):
        x,y = pos[j][:2]
        if x>=0 and pos[j+1][0]==x+1:
            for h in H:
                if all(not (1<=q-x<=h and abs(z-y)<=h) for q,z in cells):
                    during=events[h]
                    if during and j-during[-1]<h:
                        check(x>pos[during[-1]][0],'increasing records in local window')
                    during.append(j)
        cells.add((x,y))
    for h,ts in events.items():
        check(len(ts)>=R,'each record fresh')
        stats['fresh_steps'] += len(ts)
        # Disjoint h-block bound for the sharper finite proof.
        check(54*len(ts)*h <= (h+1392)*T+2*R*h+(55*h+1)*h,'finite speed')
    if len(records)<R:
        return
    stats['collision_free']+=1
    B=[]
    G=[]
    peak=0
    for j in range(T):
        x = pos[j][0]
        peak = max(peak,x)
        if pos[j+1][0]==x+1:
            B.append(peak-x)
    for j in range(R+1):
        G.append((G[-1] if G else 0)+weight(j))
    charged=0.
    for n in range(1,R+1):
        lower= n*(R//n)*(log(n)-2)
        paid=sum(G[b] for b in B if b<n)
        check(lower<=paid+1e-9,'scale')
        charged += paid*(1/G[n-1]-1/G[n])
        for a in range(0,R-n+1,n):
            end=first[a+n]
            block=set()
            for c in range(a,a+n):
                ins=[t for t in entries[c] if t<=end]
                rec=tuple(pos[t][1]-pos[outs[c][i]][1] for i,t in enumerate(ins[1:]))
                check(rec==next(k for k,v in records.items() if v==entries[c][-1])[:len(rec)],
                      'scaled prefix')
                check(rec not in block,'smaller collision inside clean block')
                block.add(rec)
                stats['scaled_prefixes']+=1
    check(charged<=len(B)+1e-8,'telescope')


def main():
    check(log(19)+8*log(19)/18+1+5/7<6,'finite constant')
    rng=Random(734654)
    for d in range(4):
        finite_checks(run(set(),d,21500),165)
    for mask in range(64):
        seed={(-(j//2),j%2) for j in range(6) if mask>>j&1}
        finite_checks(run(seed,mask%4,1800),22)
    for _ in range(40):
        seed={(rng.randint(-8,0),rng.randint(-8,8)) for _ in range(20)}
        finite_checks(run(seed,rng.randrange(4),2300),26)
    for name in ['predictions','reentries','short_codes','fresh_codes','right_steps',
                 'cut_replays','cut_collisions','power_collisions','collision_free','scaled_prefixes']:
        check(stats[name]>0,'untouched test branch '+name)
    for k,v in sorted(stats.items()):
        print(k,v)
    print('Finite replay checks passed.')


if __name__=='__main__':
    main()
