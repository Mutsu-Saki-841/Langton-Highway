"""Third sharp support and a joint obstruction for the four exceptional lengths.

Python 3.10+, with assertions enabled.  The only inputs are the same
standard words and forbidden strings as in optimal.py.  See THIRD.md.
"""
from collections import Counter, deque
from functools import cache
from gate import R, G, P, M, trace, initial, extend, placement, turn
from affine import HUB, GOOD, candidates, graph, replay, witness
from optimal import check_fold

def bend(i):
    return P + (3+i)*M + '110100001011001111001100001100101101011000011011000'
CASES = [(175,17,1,21),(176,17,2,42),(177,5,1,13),(178,41,14,70)]
L = 27

def threshold(p):
    # p is the score of the left turn with its following leg.
    return 5 if p == 0 else 6 if p < 6 else 10 if p == 6 else 12

def guard():
    # A tentative counterexample has center score at most min of the
    # two endpoint allowances. Stopping fixes that endpoint's allowance.
    def bound(index):
        return 5 if index < 0 else 6 if index < 2 else 10 if index == 2 else 12

    def stops(t, left, right):
        # Record only 7 or less of the left score.  A possible truncated
        # initial turn always contains the suffix after its first 79 bits.
        for k in range(-4 if right else 0, L+1):
            cap = bound(k) if right else threshold(left+2*k)
            if t[2] > cap:
                continue
            q = extend(t,right,bend(-1-k) if k < 0 else turn(k),
                       0 if right else 79,True)
            if q is not None:
                yield q,cap

    def legs(t, left, right, cap):
        for w in (R,G):
            if right and w == G and t[2] == cap:
                continue
            q = extend(t,right,w)
            if q is not None:
                yield q,min(7,left+int(not right and w == G))

    stats = Counter()
    def finish(t, left, right, cap, depth):
        # The tip about to be grown is the only unfinished one.
        stats[depth] += 1
        assert depth <= 8,(t[:3],left,right,cap,depth)
        assert not any(stops(t,left,right)),(t[:3],left,right,cap)
        for q,p in legs(t,left,right,cap):
            finish(q,p,right,cap,depth+1)

    for right in (False,True):
        for w,rise in ((R,2),(G,7)):
            (_,dy), cells = placement(right,w)
            assert dy == rise and min(y for x,y,c in cells) >= -4
        for k in range(-4 if right else 0,L+1):
            _, cells = placement(right,bend(-1-k) if k < 0 else turn(k),
                                 0 if right else 79)
            assert min(y for x,y,c in cells) >= -4

    todo = deque((initial(j),0) for j in range(7))
    seen = set(todo)
    while todo:
        t,left = todo.popleft()
        right = t[1] < 0
        for q,cap in stops(t,left,right):
            finish(q,left,not right,cap,0)
        for state in legs(t,left,right,12):
            if state not in seen:
                seen.add(state)
                todo.append(state)
    print('Guard states, stopped profiles',len(seen),dict(sorted(stats.items())))
    assert len(seen)==5663 and stats=={0:34971,1:24220,2:406,3:255}

def check_tower():
    cap=8
    # Clip gaps of the sorted values 0,a,a-b,a-b+c at cap.
    stop = [turn(k) for k in range(3,9)]+[P+M*9]
    n=m=0
    for w,offset,h in ((R,2,-1),(R,0,1),(turn(0),0,1),(turn(3),2,-1),
                       (turn(6),0,1),*((t,2,-1) for t in stop)):
        (u,v,f),log=trace(w)
        assert all(-6<=offset+h*y<=8 for x,y,c in log)
        if w==R:assert (u,v,f)==(0,-2,0)
        elif w!=P+M*9:assert (v,f)==(2,2)
    @cache
    def cells(w,h):
        (u,v,d), cc=trace(w, 79 if w==turn(0) else 0)
        return (h*u,h*v),tuple((h*x,h*y,c) for x,y,c in cc)
    def join(state,w,h):
        (du,dv),cc=cells(w,h)
        u,v,table=state
        t=table.copy()
        for x,y,c in cc:
            p=(u+x,v+y)
            if t.get(p,-1)==c>>1:return
            t[p]=c&1
        return u+du,v+dv,t
    s=join((0,0,{}),turn(0),1)
    for a in range(3*cap+1):
        if s is None:break
        t=join(s,turn(3),-1)
        s=join(s,R,-1)
        for b in range(3*cap+1):
            if t is None:break
            z=join(t,turn(6),1)
            t=join(t,R,1)
            for c in range(3*cap+1):
                if z is None:break
                m+=1
                # With an infinite R leg take the final anchor high.
                assert c<b+cap,(a,b,c,'infinity')
                for k in stop:
                    n+=1
                    assert join(z,k,-1) is None,(a,b,c,len(k))
                z=join(z,R,-1)
    print('terminal triple',m,n)
    assert (m,n)==(3127,21889)

def check(edges,words,r,a,b,theta):
    c=(r-174)*a-10*b
    bad=[int(s[:14] not in GOOD[14]) for s in words]
    # candidates() uses a bound of -2*theta or 0, respectively.
    cost=[2*(a*int(s[:r] not in GOOD[r])-(28*a+b)*d)
          for s,d in zip(words,bad)]
    for partial in (False,True):
        total=0
        seen={}
        for s,k,t in candidates(edges,words,bad,cost,theta,partial):
            total+=1
            if replay(s+words[HUB]) is None:continue
            assert s not in seen and t%2 == 0
            seen[s]=k,t//2
        if partial:
            need={turn(i)[z:]:(10+i,c-b*i)
                  for i in range(L+1) if c-b*i>0 for z in range(1,255-r)}
        else:
            need={R:(0,0)}
            if 6*b-(r-176)*a<theta:need[G]=(6,a*(r-176)-6*b)
            for i in range(L+1):
                if c-b*i>-theta:need[turn(i)]=10+i,c-b*i
            if r in (176,177):
                for i in range(4):
                    need[bend(i)]=(9+i,a*(r-177)-(9+i)*b)
        print(r,'fragment' if partial else 'return','raw, accepted, required',
              total,len(seen),len(need),flush=True)
        assert seen==need,([(len(s),seen[s]) for s in seen.keys()-need.keys()][:10],
                            [(len(s),need[s]) for s in need.keys()-seen.keys()][:10])

def verify_graph():
    check_fold()
    edges,_,words=graph(include_history=True)
    assert words[HUB]==(R*2)[:180] and len(edges)==69931
    for case in CASES:check(edges,words,*case)

def main():
    verify_graph()
    check_tower()
    actual,_=witness(turn(0)+turn(3)+R*2+turn(7))
    print('Three-turn witness mass K N175..178',*actual)
    assert actual==[181,40,1123,1126,1129,1132]
    guard()
    print('PASS')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python without -O')
    main()

