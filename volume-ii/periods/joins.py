"""Filter two direct-marker joins by both prehistories, then test triples."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from check_strip import STEP,LEGAL,move
import sys

def trace(w,x=0,y=0):
    h=0;before={};after={}
    for c in w:
        b=int(c)
        if after.get((x,y),b)!=b:raise ValueError('inconsistent visits')
        before.setdefault((x,y),b)
        after[x,y]=1-b
        x,y,h=move(x,y,h,b)
    return before,after,(x,y,h)

@lru_cache(None)
def past(w):
    x=y=h=0;post={}
    for c in w[::-1]:
        dx,dy=STEP[h];x-=dx;y-=dy
        post.setdefault((x,y),1-int(c))
        h=(h-1+2*int(c))%4
    return post

def possible(x,y,h,word,board,count):
    if not count:return True
    p=x,y;old=board.get(p)
    opts=[old] if old is not None else ([0] if x+y>=0 else [0,1])
    for b in opts:
        w=word+str(b)
        if w not in LEGAL:continue
        board[p]=1-b
        if possible(*move(x,y,h,b),w[1:],board,count-1):return True
    if old is None:board.pop(p,None)
    else:board[p]=old
    return False

def collect(src,cap,via):
    heads=Path('heads-certified.txt').read_text().split()
    allowed=defaultdict(set)
    for row in Path('histories.txt').read_text().splitlines():
        i,w=row.split();allowed[int(i)].add(w)
    data=[]
    sizes=Counter()
    from time import monotonic
    then=monotonic()
    for line in Path(src).read_text().splitlines():
        a,b,d,s=line.split();a=int(a);b=int(b);d=int(d)
        if via:s+='0000111101'
        sizes['all']+=1
        if s[-45:] not in allowed[b]:continue
        sizes['target']+=1
        w=s+heads[b]
        pre,post,end=trace(w)
        prefixes=[u for u in allowed[a] if all(pre.get(p,c)==c for p,c in past(u).items())]
        if not prefixes:continue
        sizes['source']+=1
        if not possible(*end,w[-7:],post.copy(),cap-62):continue
        sizes['future']+=1
        data.append((a,b,d,s))
    print('cap',cap,'counts',sizes,'elapsed',round(monotonic()-then,2))
    print('gap',sorted(Counter(len(s)for a,b,d,s in data).items()))
    print('shift',sorted(Counter(d for a,b,d,s in data).items()))
    if sizes['all'] not in (36066,56950) or sizes['source']!=11809 or len(data)!=3310:
        raise ArithmeticError('direct result')
    if min(len(w) for i,j,d,w in data)!=124:raise ArithmeticError('minimum')
    return data

def triples(data,via):
    heads=Path('heads-certified.txt').read_text().split()
    common=set(a for a,b,d,s in data)&set(b for a,b,d,s in data)
    left,right=defaultdict(list),defaultdict(list)
    for a,b,d,w in data:
        if b in common:
            r=1+via
            _,post,end=trace(w,-r-d,d-r)
            if end!=(0,0,0):raise ValueError('position')
            left[b].append(post)
        if a in common:
            pre,_,end=trace(w+heads[b])
            right[a].append(pre)
    n=ok=0
    for k in common:
        for post in left[k]:
            for pre in right[k]:
                n+=1
                if all(post.get((x,y),0 if x+y>=-2*(1+via) else c)==c for (x,y),c in pre.items()):ok+=1
    print('common',sorted(common),'pairs',n,'compatible',ok)
    if n!=13186 or ok:raise ValueError('triple')


def inside(data):
    """No U in the other frame lies strictly inside a direct gap <=156."""
    heads=Path('heads-certified.txt').read_text().split()
    lookup={w:i for i,w in enumerate(heads)}
    allowed=defaultdict(set)
    for line in Path('histories.txt').read_text().splitlines():
        i,u=line.split()
        allowed[int(i)].add(u)
    overlaps=0
    for a,b,d,w in data:
        word=w+heads[b]
        for t in range(1,len(w),2):
            k=lookup.get(word[t:t+62])
            if k is None:continue
            overlaps+=1
            if any(u.endswith(word[max(0,t-45):t]) for u in allowed[k]):
                raise ArithmeticError('possible perpendicular record')
    print('perpendicular head overlaps',overlaps,'with prehistory',0)

def extended(data,files):
    """When the sum is <300 and one gap exceeds 156, the other is <=140."""
    heads=Path('heads-certified.txt').read_text().split()
    left,right=defaultdict(list),defaultdict(list)
    for a,b,d,w in data:
        if len(w)>140:continue
        left[b].append((len(w),trace(w,-1-d,d-1)[1]))
        right[a].append((len(w),trace(w+heads[b])[0]))
    def valid(pre,post):
        return all(post.get((x,y),0 if x+y>=-2 else c)==c for (x,y),c in pre.items())
    def check(file,lo,hi,expected):
        m=rows=0
        with open(file) as f:
            for line in f:
                a,b,d,w=line.split()
                a,b,d=int(a),int(b),int(d)
                l=len(w)
                if not lo<=l<=hi:raise ArithmeticError('gap')
                rows+=1
                if a in left:
                    pre=None
                    for z,post in left[a]:
                        if z+l>298:continue
                        if pre is None:pre=trace(w+heads[b])[0]
                        m+=1
                        if valid(pre,post):raise ArithmeticError('short first')
                if b in right:
                    post=None
                    for z,pre in right[b]:
                        if z+l>298:continue
                        if post is None:post=trace(w,-1-d,d-1)[1]
                        m+=1
                        if valid(pre,post):raise ArithmeticError('long first')
        print('range',lo,hi,'rows',rows,'pairs',m,'compatible',0)
        if (rows,m)!=expected:raise ArithmeticError('extended counts')
    check(files[0],158,166,(273814,55206))
    check(files[1],168,174,(1178309,36030))

if __name__=='__main__':
    if len(sys.argv) not in (2,4):raise SystemExit('joins.py short [medium long]')
    out=collect(sys.argv[1],102,0)
    triples(out,0)
    inside(out)
    if len(sys.argv)==4:extended(out,sys.argv[2:])
