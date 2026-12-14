"""Cold audit of the 18*alpha^n square bound. Only input: ../blocked.txt.

No project modules or cached labels are used. Run with Python 3.10+.
All certificate conditions are checked even when Python is run with -O.
"""
from collections import Counter, defaultdict, deque
from hashlib import sha256
from math import gcd
from pathlib import Path


def check(cond, why):
    if not cond:
        raise ArithmeticError(why)


class Scalar:
    """Exact (a + b sqrt(17)) / d. Only integer arithmetic and order tests."""
    __slots__=("a","b","d")

    def __init__(self,a,b=0,d=1):
        check(d>0,"nonpositive denominator")
        g=gcd(a,b,d)
        self.a,self.b,self.d=a//g,b//g,d//g

    def __add__(self,x):
        if isinstance(x,int):
            x=Scalar(x)
        return Scalar(self.a*x.d+x.a*self.d,self.b*x.d+x.b*self.d,self.d*x.d)

    __radd__=__add__

    def __neg__(self):
        return Scalar(-self.a,-self.b,self.d)

    def __sub__(self,x):
        return self+(-x)

    def __rsub__(self,x):
        return x+(-self)

    def __mul__(self,x):
        if isinstance(x,int):
            return Scalar(self.a*x,self.b*x,self.d)
        return Scalar(self.a*x.a+17*self.b*x.b,
                      self.a*x.b+self.b*x.a,self.d*x.d)

    __rmul__=__mul__

    def __lt__(self,x):
        t=self-x
        a,b=t.a,t.b
        if b==0:
            return a<0
        if a>=0:
            return b<0 and a*a<17*b*b
        return b<0 or a*a>17*b*b

    def floor(self):
        # sqrt(17) < 5, followed by exact bisection using the order test.
        span=5*abs(self.b)
        lo=(self.a-span)//self.d
        hi=(self.a+span)//self.d+1
        while hi>lo+1:
            k=(lo+hi)//2
            if self<k:
                hi=k
            else:
                lo=k
        check(not self<lo and self<lo+1,"floor")
        return lo

    def __eq__(self,x):
        t=self-x
        return t.a==0 and t.b==0

    def __repr__(self):
        return f"({self.a}{self.b:+d}sqrt(17))/{self.d}"


Q=Scalar(3,1,4)
INV=Scalar(-3,1,2)
power={0:Scalar(1)}
for k in range(1,24):
    power[k]=power[k-1]*Q
    power[-k]=power[1-k]*INV
check(Q*INV==1 and 2*Q*Q==3*Q+1,"quadratic root")
B=(1000,837,407,-93,-265,-35,265,175)
R=7
D=3000
SIDE={"0":-1,"1":1}


def opposite(s):
    return s.translate(str.maketrans("01","10"))


def collision(s,first_axis):
    """Construct the actual edge vectors and compare turn determinants."""
    x=y=0
    prev=None
    last={}
    for j,ch in enumerate(s):
        dx,dy=(SIDE[ch],0) if j%2==first_axis else (0,SIDE[ch])
        if prev is not None:
            # East to north has determinant +1, a left turn on black.
            sign=prev[0]*dy-prev[1]*dx
            if last.get((x,y))==sign:
                return True
            last[x,y]=sign
        x+=dx
        y+=dy
        prev=dx,dy
    return False


def trie(words):
    # Build a failure automaton over proper prefixes. The empty state is
    # only used during construction and when inserting the first sign.
    nodes={w[:j] for w in words for j in range(len(w))}
    failure={"":""}
    transition={}
    for v in sorted(nodes,key=lambda x:(len(x),x)):
        transition[v]={}
        for sign in SIDE:
            w=v+sign
            if w in words:
                continue
            if w in nodes:
                transition[v][sign]=w
                failure[w]=transition[failure[v]][sign] if v else ""
            elif sign in transition[failure[v]]:
                transition[v][sign]=transition[failure[v]][sign]
    for v in nodes:
        for sign in SIDE:
            w=v+sign
            if any(w.endswith(b) for b in words):
                check(sign not in transition[v],"missing rejection")
            else:
                z=max((u for u in nodes if w.endswith(u)),key=len)
                check(transition[v][sign]==z,"incorrect failure link")
    del transition[""]
    return transition


def labels(graph):
    """Synchronous finite-horizon minimisation towards a constant negative tail."""
    value={v:-Q-Scalar(1,0,2) for v,edges in graph.items() if edges.get("0")==v}
    for depth in range(1,len(graph)+1):
        nxt=dict(value)
        for v,edges in graph.items():
            for sign,w in edges.items():
                if w not in value:
                    continue
                d=SIDE[sign]
                cost=power[d]*value[w]-SIDE[v[-1]]*d
                if v not in nxt or cost<nxt[v]:
                    nxt[v]=cost
        if nxt==value:
            break
        value=nxt
    check(value.keys()==graph.keys(),"incomplete leading labels")
    check(not min(value.values())<Scalar(-5,0,2) and
          not Scalar(7,0,2)<max(value.values()),"leading range")
    slack={}
    for v,row in graph.items():
        for sign,w in row.items():
            g=SIDE[v[-1]]*SIDE[sign]
            s=power[SIDE[sign]]*value[w]-value[v]-g
            check(not s<0,"leading edge")
            slack[v,sign]=s
    print("Single prefix states, arcs, tight arcs",len(graph),len(slack),
          sum(x==0 for x in slack.values()))
    print("Leading minimum, maximum",min(value.values()),max(value.values()))
    return slack


def projected(graph,prefix):
    v=prefix[0]
    for b in prefix[1:]:
        v=graph[v][b]
    return v


def combined(words,graph,slack):
    # The union of the two forbidden languages gives a single prefix
    # machine, so no Cartesian product or pruning of a product is needed.
    joint=trie(words|{opposite(w) for w in words})
    image={v:(projected(graph,v),projected(graph,opposite(v))) for v in joint}
    check(len(set(image.values()))==len(joint),"projection collision")
    edges=[]
    for v,(u,t) in image.items():
        for b in SIDE:
            c=opposite(b)
            allowed=b in graph[u] and c in graph[t]
            check((b in joint[v])==allowed,"projection domain")
            if allowed:
                w=joint[v][b]
                check(image[w]==(graph[u][b],graph[t][c]),"projection transition")
                edges.append((v,w,SIDE[b],SIDE[v[-1]]*SIDE[b],slack[u,b],slack[t,c]))
    print("Union prefix states and arcs",len(joint),len(edges))
    return joint,edges


def clip(x):
    return max(-R,min(R,x))


def corrections(joint,edges):
    # For each step sign, partition the integers by (clipped before, after).
    # The two infinite fibres are monotone in the growing exponential.
    groups=defaultdict(list)
    for sign in (-1,1):
        for s in range(-R-1,R+2):
            groups[sign,clip(s),clip(s+sign)].append(s)
    classes=defaultdict(list)
    for (sign,x,y),levels in groups.items():
        if x==y:
            check(abs(x)==R,"unexpected infinite fibre")
            m=min(map(abs,levels))
            if x>0:
                a,b=power[m],Scalar(0)
            else:
                a,b=Scalar(0),power[m]
        else:
            check(levels==[x],"non-singleton finite fibre")
            a,b=power[x],power[-x]
        classes[sign].append((x,y,a,b))
    print("Height classes (-,+)",len(classes[-1]),len(classes[1]))

    incoming=defaultdict(list)
    constraints=[]
    for v,w,sign,g,up,down in edges:
        for h,k,a,b in classes[sign]:
            s=v,h
            t=w,k
            margin=a*up+b*down+Scalar(g*B[abs(h)],0,500)-Scalar(1,0,3)
            n=(D*margin).floor()
            incoming[t].append((s,n))
            constraints.append((s,t,margin,n))
    # Shortest label-to-sink distances, with a zero arc to the sink
    # from every vertex. Relax predecessors via a work queue.
    keys=[(v,r) for v in sorted(joint) for r in range(-R,R+1)]
    loss={x:0 for x in keys}
    todo=deque(keys)
    pending=set(keys)
    while todo:
        t=todo.popleft()
        pending.remove(t)
        for s,n in incoming[t]:
            candidate=loss[t]-n
            if candidate>loss[s]:
                check(candidate<=9*D,"correction exceeds allowed range")
                loss[s]=candidate
                if s not in pending:
                    todo.append(s)
                    pending.add(s)
    tight=0
    for s,t,margin,n in constraints:
        check(loss[t]-loss[s]<=n,"rounded margin")
        residual=D*margin+loss[s]-loss[t]
        check(not residual<0,"unrounded margin")
        tight+=int(residual==0)
    print("Correction states, constraints, exact tight arcs",len(loss),
          len(constraints),tight)
    print("Scaled correction interval",-max(loss.values()),-min(loss.values()))
    data="".join(f"{v} {r} {-loss[v,r]}\n" for v,r in keys)
    print("Sorted correction digest",sha256(data.encode("ascii")).hexdigest())


def domain(n,triangle):
    """All finite colourings at once, by sets of reachable partial boards."""
    sites=[(x,y) for x in range(n) for y in range(n) if not triangle or x+y<n]
    index={z:1<<i for i,z in enumerate(sites)}
    layer={(x,y,a,b,0,0) for x,y in sites for a,b in ((1,0),(0,-1),(-1,0),(0,1))}
    steps=0
    while layer:
        steps+=1
        check(steps<=64,"unresolved small domain")
        later=set()
        for x,y,dx,dy,white,black in layer:
            m=index[x,y]
            if not black & m:
                if (x+dy,y-dx) in index:
                    later.add((x+dy,y-dx,dy,-dx,white & ~m,black | m))
            if not white & m:
                if (x-dy,y+dx) in index:
                    later.add((x-dy,y+dx,-dy,dx,white | m,black & ~m))
        layer=later
    return steps


def range_bounds():
    exits=[0]+[domain(n,True) for n in range(1,7)]
    check(exits==[0,1,3,7,17,27,45],"corner exits")
    print("Corner lengths 1 to 6",exits[1:])
    # The symmetric partial sums of B are positive. The last summand
    # remains strictly positive on the whole tail.
    partial=B[0]
    for b in B[1:]:
        partial+=2*b
        check(partial>0,"field correction partial sum")
    check(B[-1]>0,"sign of tail")
    def field(r):
        return power[r]+power[-r]-Scalar(B[min(abs(r),R)],0,500)
    check(all(not field(k)<0 for k in range(R+1)),"nonnegative field")
    for n in range(1,15):
        if n<=2:
            bound=domain(n,False)
            width=-1
        else:
            # Direct sum over the original square, without layer counts.
            area=sum(field(x+y-n+1) for x in range(n) for y in range(n))
            options=[]
            for a in range(min(6,n-1)+1):
                width=n-1-a
                span=6*(power[width]+power[-width])+9
                upper=1+2*exits[a]+3*(area+span)
                options.append((upper.floor(),width))
            bound,width=min(options)
        check(not 18*power[n]<bound,"small square bound")
        print(f"n={n:2d} central width={width:2d} bound={bound:5d}")
    # For n>=15, cut off two side-six triangles, keep the central band.
    # The factor of alpha^n for the board is bounded by 6Q/(Q-1)^2.
    # Account for the growing head term before any rounding of this sum.
    residual=(18-18*power[-7])*(Q-1)*(Q-1)-6*Q
    check(not residual<0,"coefficient of the uniform tail")
    # All quantities on the left increase with n, and the remaining head
    # term 18 Q^(7-n) decreases. It is enough to check n=15.
    rem=1+2*exits[6]+27+18*power[-8]
    check(not power[15]*residual<rem*(Q-1)*(Q-1),"uniform tail at 15")
    print("Uniform tail n >= 15 verified")


def main():
    words=set((Path(__file__).resolve().parents[1]/"blocked.txt").read_text(
        encoding="ascii").split())
    check(len(words)==29 and all(set(w)=={"0","1"} for w in words),"input")
    check(all(collision(w,k) for w in words for k in (0,1)),"physical conflict")
    print("Contradictions by word length",sorted(Counter(map(len,words)).items()))
    graph=trie(words)
    joint,edges=combined(words,graph,labels(graph))
    corrections(joint,edges)
    range_bounds()
    print("PASS")


if __name__=="__main__":
    main()

