"""Local rigidity at the least cost of a long standard departure."""
from ports import W,need,factors,move,product,replay,fresh

def run(a,k=14,cap=7,lim=256):
 s=W*8+W[:a]
 p,_,cells=replay(s);n=0;deep=0;sol=None
 def dfs(x,g,cost):
    nonlocal n,deep,sol
    n+=1;deep=max(deep,len(g))
    if len(g)>=lim:
        sol=(sol or [])+[g];return False
    o=cells.get(x[:2])
    for b in (0,1):
        if (o is not None and b!=o) or (not g and b==int(W[a])):continue
        t=g+str(b)
        c=cost+int((s+t)[-k:]not in factors(W,k))
        if c>=cap:continue
        cells[x[:2]]=1-b
        if dfs(move(x,b),t,c):return True
        if o is None:del cells[x[:2]]
        else:cells[x[:2]]=o
 dfs(p,'',0); return n,deep,sol

def initial_guard():
    # A physical 93-letter word with all 14-blocks standard
    # always begins with 21 standard bits.
    A=factors(W,14);B=factors(W,21)
    n=0;live=[]
    board={}
    def dfs(w,p):
        nonlocal n
        n+=1
        if len(w)==93:
            need(w[:21]in B)
            live.append(w)
            return
        for b in range(2):
            v=w+str(b)
            if len(v)>=14 and v[-14:]not in A:continue
            old=board.get(p[:2])
            if old is not None and old!=b:continue
            board[p[:2]]=1-b
            dfs(v,move(p,b))
            if old is None:del board[p[:2]]
            else:board[p[:2]]=old
    dfs('',(0,0,1))
    need(len(live)==202)
    print('93-letter guard',n,'nodes',len(live),'survivors')


def partitions(n,d):
    # Coefficient of product(1-z^j)^(-1) over j=1..d.
    if n<0:return 0
    a=[1]+[0]*n
    for j in range(1,d+1):
        for i in range(j,n+1):a[i]+=a[i-j]
    return a[-1]


def top(e,d,k):
    """All profiles at exact entry e with N_k <= (k-8)*d and
    d finite maximal matches of length >= max(12000,k+300).
    This function computes the main stratum, not the full count."""
    need(k>=14 and d>=1 and e>=0)
    h=max(12000,k+300)-7
    a=h+(14-h)%104
    b=h+(e-(d-1)*14-h)%104
    n=(e-(d-1)*a-b)//104
    if a==b:return partitions(n,d)
    if n<0:return 0
    # One exceptional part, d-1 unordered parts.
    v=[1]*(n+1)
    for j in range(1,d):
        for t in range(j,n+1):v[t]+=v[t-j]
    return v[-1]


def check():
    initial_guard()
    for cap in (6,7):
        total=deep=0
        for a in fresh(W):
            n,b,s=run(a,cap=cap)
            total+=n
            if cap==7 and a==14:need(s==[(W*3)[:256]])
            else:
                need(not s)
                deep=max(deep,b)
        print('cost at most',cap-1,'nodes',total,'deepest excluded phase',deep)
    for k in range(14,22):
        total=deep=0
        for a in fresh(W):
            n,b,s=run(a,k,cap=k-7)
            total+=n
            if a==14:need(s==[(W*3)[:256]])
            else:
                need(not s)
                deep=max(deep,b)
        test=W*8+W[:14]+(W*3)[:256]
        t=104*8+14
        need([j for j in range(t-k+1,len(test)-k+1)if test[j:j+k]not in factors(W,k)]==list(range(t-k+1,t-7)))
        print('k',k,'nodes',total,'longest eliminated phase',deep,'unique survivor')
    for k in (14,21,13000):
        for d in (1,2,3,4,5):
            for e in (14*d+104*2000,14*d+2+104*2000):
                need(top(e,d,k)>=1)
    print('PASS')

if __name__=='__main__':check()
