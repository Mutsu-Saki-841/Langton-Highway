"""Finite certificate for coordinate motion in the language of 8-windows.
The only physics check is alternation at repeated sites of a nine-letter factor."""
from hashlib import sha256

W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
D=((0,1),(1,0),(0,-1),(-1,0))


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def solve(scale, cost, diag):
    factors=sorted({(W+W)[i:i+8] for i in range(len(W))})
    states=sorted({(f,h) for f in factors for h in range(4)})
    edges=[]
    def physical(f):
        x=y=h=0
        before={}
        for b in f:
            if before.get((x,y))==b:return False
            before[x,y]=b
            h=(h+1-2*int(b))%4
            x+=D[h][0];y+=D[h][1]
        return True
    extensions=[f+b for f in factors for b in '01' if f[1:]+b in factors and physical(f+b)]
    for f in extensions:
        for h in range(4):
            g=(h+1-2*int(f[-1]))%4
            x,y=D[g]
            edges.append(((f[:-1],h),(f[1:],g),scale*(x+diag*y)-cost))
    pot={u:0 for u in states}
    for step in range(1,len(states)+2):
        out=pot.copy()
        for a,b,s in edges:
            out[b]=max(out[b],pot[a]+s)
        if out==pot:
            break
        pot=out
    else:
        raise ArithmeticError('no certificate')
    check(min(pot.values())==0 and all(pot[b]-pot[a]>=s for a,b,s in edges),'potential')
    # Apply this to steps numbered 8 and up. Add at most eight unconstrained first steps.
    print('coordinate', 'x+y' if diag else 'x', 'states', len(states), 'edges', len(edges),
          'iterations',step,'bound',scale,cost,max(pot.values()))
    for w in sorted({s[0] for s in states}):
        print(w, *(pot[w,h] for h in range(4)))
    data=' '.join(str(pot[u]) for u in states)
    print('potential sha256',sha256(data.encode('ascii')).hexdigest())


if __name__=='__main__':
    check(len(W)==104 and set(W)=={'0','1'},'period')
    solve(4,1,False)
    solve(7,2,True)
