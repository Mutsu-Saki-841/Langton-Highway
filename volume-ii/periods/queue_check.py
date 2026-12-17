"""Strip queue, reverse breadth-first order, and reconstruction on every P104 cut."""
from collections import Counter
from cycle_remainders import sample

D = [(0,1),(1,0),(0,-1),(-1,0)]


def trace(word,heading):
    x = y = 0
    result = []
    for c in word:
        b = int(c)
        result.append((x,y,heading,b))
        heading = (heading+1-2*b)%4
        u,v = D[heading]
        x += u
        y += v
    assert heading==result[0][2]
    return result,(x,y)


def move(p,v,scale=1):
    x,y,*q = p
    return (x+scale*v[0],y+scale*v[1],*q)


def queue(data,v,form,c):
    p=len(data)
    u=lambda x: x[0]+form*x[1]-c
    L=u(v)+c
    assert L>0
    events=[]
    for i,pos in enumerate(data):
        q=u(pos)//L
        events.append((i-q*p,move(pos,v,-q)))
    events.sort()
    visits={}
    parts=[]
    for i,(t,z) in enumerate(events):
        assert 0<=u(z)<L
        x,y,h,b=z
        assert visits.get((x,y),0)==b
        visits[x,y]=1-b
        if i==0 or t!=events[i-1][0]+1:
            parts.append([])
        parts[-1].append(z)
    ins=[]
    outs=[]
    children=[]
    strips=[]
    call=0
    for j,part in enumerate(parts):
        z=part[0]
        e=tuple(z[:3])
        a=move(e,D[e[2]],-1)
        if u(a)<0:
            ins.append(e)
            children.append([])
            strips.append([])
            assert len(ins)==len(outs)+1
        else:
            assert u(a)==L and u(z)==L-1
        strips[-1].extend(part)
        x,y,h,b=part[-1]
        f=(h+1-2*b)%4
        endpoint=move((x,y,f),D[f])
        if u(endpoint)<0:
            outs.append(endpoint)
            assert len(outs)==len(ins)
            continue
        assert u(endpoint)==L
        assert endpoint==move(ins[call],v)
        if call==len(ins)-1:
            assert j==len(parts)-1
        else:
            assert call<len(outs)
            assert tuple(parts[j+1][0][:3])==move(outs[call],v)
            children[-1].append(call)
            strips[-1].append(call)
        call+=1
    k=len(ins)
    assert call==k and len(parts)==2*k-1
    dags=[k-1]
    bfs=[]
    while dags:
        bfs+=dags
        dags=[y for j in dags for y in reversed(children[j])]
    assert bfs==list(range(k-1,-1,-1))
    def expand(j,d):
        for obj in strips[j]:
            if isinstance(obj,int):
                yield from expand(obj,d+1)
            else:
                yield move(obj,v,d)
    ans=list(expand(k-1,0))
    # The final ingress can recur at the same coordinate and heading.
    base=max(t for t,z in events if tuple(z[:3])==ins[-1] and z==ans[0])
    actual=[move(data[(base+t)%p],v,(base+t)//p) for t in range(p)]
    assert actual==ans
    word=''.join(str(e[-1]) for e in ans)
    fresh,delta=trace(word,ans[0][2])
    assert delta==v
    assert [move(z,ans[0][:2]) for z in fresh]==ans
    if form==0 and L==2:
        assert p<=12*(2*k-1)**2-4*(2*k-1)
        assert p<=24*(2*k-1)
    return k,tuple(map(len,children))


def main():
    if not __debug__:
        raise RuntimeError('run without -O')
    W=sample()[1]
    number=Counter()
    for repeats in range(1,7):
        for h in range(4):
            path,v=trace(W*repeats,h)
            for form in (0,1):
                L=v[0]+form*v[1]
                for c in range(L):
                    k,children=queue(path,v,form,c)
                    if repeats==1:
                        print('normal=(1,%d)'%form,'v=',v,'cut=',c,'k=',k,'children=',children)
                    number[form]+=1
    print('all cuts passed',dict(number))


if __name__=='__main__':
    main()
