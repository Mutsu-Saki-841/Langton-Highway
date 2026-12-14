"""Maximal standard intervals in physical words. Python 3.10+, no packages.
W is the original highway and V is its reverse complement.
Heading 0,1,2,3 means north,east,south,west. F=x+y, D=x-y.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from itertools import product
W=('1011000011011000011000011010000101111000010010000111'
   '1010000100001111010000101100111100110000110010110110')
def need(ok,msg=None):
    if not ok:raise ValueError(msg)
def rc(w):return w[::-1].translate(str.maketrans('01','10'))
V=rc(W)
def move(p,b):
    f,d,h=p
    h=(h+1-2*int(b))%4
    return f+(1 if h<2 else -1),d+(1 if h in (1,2) else -1),h
def trace(w,p=(0,0,1)):
    for b in w:
        yield p,int(b)
        p=move(p,b)
def replay(w,p=(0,0,1),board=None):
    if board is None:board={}
    init=set()
    for j,b in enumerate(w):
        f,d,h=p
        if (f,d) not in board:
            if b=='1':init.add((f,d))
        elif board[f,d]!=int(b):raise ValueError((j,p,b,board[f,d]))
        board[f,d]=1-int(b)
        p=move(p,b)
    return p,init,board

def fresh(w):
    p=(0,0,1);s=set();out=[]
    for i,b in enumerate(w*9):
        if p[:2]not in s and i>=104*8:out.append(i%104)
        s.add(p[:2])
        p=move(p,b)
    return out

@lru_cache(None)
def factors(w,k):return { (w+w)[i:i+k] for i in range(104)}

def link_table():
    d={}
    for line in Path(__file__).with_name('links.txt').read_text(encoding='ascii').splitlines():
        s,a,k,b=line.split()
        need(s in 'WV'and 4<=int(k)<=8 and b and set(b)<=set('01'))
        need((s,int(a))not in d)
        d[s,int(a)]=int(k),b
    return d
LINKS=link_table()
def joint(s,a):
    u=LINKS[s,a][1]
    return W[:a]+u if s=='W' else rc(u)+W[104-a:]
def allowed(k,s):
    return [a for (name,a),(K,b)in LINKS.items()if K>=k and name==s]
def residue_table(k):
    need(1<=k<=8)
    return {(a+b)%104:(b,a)for a in allowed(k,'W')for b in allowed(k,'V')}

def exclude(w,a,k):
    """A failed tree is complete. No heuristic pruning or node cap.
    Try all colorings after a forced discrepancy and reject if any can
    be continued for 24 bits including the discrepancy."""
    s=w*8+w[:a]
    start,_,board=replay(s)
    accept=factors(w,k)
    def visit(p,t):
        need(len(t)<24,(a,k,t))
        old=board.get(p[:2])
        best=0;n=1
        for b in (0,1):
            if not t and b==int(w[a]):continue
            if old is not None and old!=b:continue
            if (s+t+str(b))[-k:]not in accept:continue
            board[p[:2]]=1-b
            m,d=visit(move(p,b),t+str(b))
            n+=m;best=max(best,d+1)
            if old is None:del board[p[:2]]
            else:board[p[:2]]=old
        return n,best
    return visit(start,'')


def check():
    need(len(factors(W,20))==104)
    need(len(factors(W,4))==16)
    a,ink,board=replay(W*8)
    need(a==(32,0,1) and len(ink)==13)
    f={p[0] for p,b in trace(W)}
    need((min(f),max(f))==(0,10))
    need(len({p[:2] for p,b in trace(W)})>13)
    for s,w in [('W',W),('V',V)]:
        need(len(fresh(w))==22)
        need(allowed(4,s)==fresh(w))
        print(s,'fresh',*fresh(w))
    for (s,a),(k,u) in LINKS.items():
        w=W if s=='W' else V
        y=joint(s,a)
        need(u[0]!=w[a])
        # A central link and all possibly interacting highway copies.
        whole=W*16+y+W*16
        replay(whole)
        need(all(whole[i:i+k]in factors(W,k)for i in range(len(whole)-k+1)))
        end,_,_=replay(y)
        fs=[p[0]for p,b in trace(y)]
        need(end[2]==1 and -8<=end[0]<=14)
        need(-11<=min(fs)and max(fs)<=20 and len(y)<=276)
    sizes=[]
    for k in range(4,9):
        total=deep=failed=0
        for s,w in [('W',W),('V',V)]:
            for a in fresh(w):
                if a in allowed(k,s):continue
                n,m=exclude(w,a,k)
                total+=n;deep=max(deep,m);failed+=1
        pairs=residue_table(k)
        sizes.append(len(pairs))
        print('k',k,'failures',failed,'tree nodes',total,'max extra length',deep)
        print('  forward',*allowed(k,'W'))
        print('  reverse',*allowed(k,'V'))
        print('  residues',len(pairs),*sorted(pairs))
    need(sizes==[102,101,88,60,32])
    need(set(range(104))-set(residue_table(4))=={9,10})
    print('PASS')
if __name__=='__main__':check()
