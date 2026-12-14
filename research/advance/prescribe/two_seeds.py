"""Optimize the number of initial boards when one target must work at all widths.

The first board handles width five. For n>=2 a different, uniquely mass-minimal
board handles every width from six on. The latter is encoded by 14 sites and
an arithmetic progression, so the compressed output also works at huge n.
"""
from pathlib import Path
import argparse,sys,json
from itertools import product
from functools import cache
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'prices'))
from three import W,replay,profile,check,LEGAL
from exact import solve

def field(bits):
    x=y=d=0
    moves=[(0,1),(1,0),(0,-1),(-1,0)]
    last={};ink=[]
    for t in bits:
        if last.get((x,y))==t:return None
        if t=='1' and (x,y)not in last:ink.append((x,y))
        last[x,y]=t
        d=(d+(1 if t=='0'else -1))%4
        a,b=moves[d];x+=a;y+=b
    return tuple(ink)

@cache
def tail(j):
    s=field((W*7)[j:j+520])
    check(s is not None)
    w,p,d,h,z,visited=replay(s,0)
    check(h==j and all(complex(*v)in visited for v in s))
    return s

def straight(n):
    if type(n)!=int or n<0:raise ValueError('n>=0')
    if not n:return dict(mass=11,phase=4,entry=0,last=list(tail(4)),
                         line=dict(first=(0,0),step=(0,0),count=0))
    k=(n-1)//2
    if n%2:
        t=[(1+k+y,k-x)for x,y in tail(102)]
        line=dict(first=(1,0),step=(1,1),count=k)
    else:
        t=[(1+k-x,-1-k-y)for x,y in tail(102)]
        line=dict(first=(1,-1),step=(1,-1),count=k)
    return dict(mass=k+14,phase=102,entry=n,last=t,line=line)

def expand(v):
    u=v['line'];x,y=u['first'];a,b=u['step']
    return [(x+j*a,y+j*b)for j in range(u['count'])]+v['last']

def answer(n):
    z=straight(n)
    if n<2:
        return dict(target=n,boards=1,minimum_total=z['mass'],minimum_cap=z['mass'],all=z)
    s,e=solve(n)
    return dict(target=n,boards=2,minimum_total=z['mass']+len(s),minimum_cap=z['mass'],
                width5=dict(mass=len(s),sites=list(s),entry=e),from6=z)

def rows(n,r):
    live=[('',j)for j in range(104)]
    for t in range(n):
        out=[]
        for s,j in live:
            for b in '01':
                word=b+s+(W*7)[j:j+520]
                if word[:r]not in LEGAL[r] and field(word)is not None:out.append((b+s,j))
        live=out
    for s,j in live:
        pts=field(s+(W*7)[j:j+520])
        w,p,d,h,drift,first=replay(pts,n)
        check(h==j and w[:n]==s and profile(w)[0][r]==n)
        yield len(pts),j,s,max((max(abs(x),abs(y))for x,y in pts),default=0)

def verify():
    bad={}
    for r in (5,6):
        bad[r]=sorted(s for s in map(''.join,product('01',repeat=r))
                      if s not in LEGAL[r] and field(s)is not None)
    check(bad[5]==['01010'])
    check(bad[6]==['001010','010011','010100','010101','101001','101010','110111','111011'])
    print('physical bad words',bad)
    q=list(rows(0,5));check(len(q)==104)
    check(sorted((m,j)for m,j,s,r in q if m<=11)==[(11,4),(11,37)])
    five=sorted(rows(1,5));print('width five, entry one',five)
    check([v[:3]for v in five]==[(14,102,'0'),(15,24,'0')])
    print('six-bad prefixes as (mass,phase,word,radius)')
    for n in range(1,9):
        a=sorted(rows(n,6));print(n,a)
        k=(n-1)//2
        check(a[0][:3]==(14+k,102,'0'*(2-n%2)+'10'*k))
        check(a[1][0]>a[0][0])
        if n>=5:
            words=['0'*(2-n%2)+'10'*k]
            if n%2==0:words.append('10'*(k+1))
            check(sorted((s,j)for m,j,s,t in a)==sorted((s,j)for s in words for j in (24,102)))
    # Predecessor grammar of the two surviving alternating suffixes.
    for u,start in [('01010','01'),('10101','0'),('00101','')]:
        check(''.join(b for b in '01' if b+u in bad[6])==start)
    for j in (24,102):
        pts=tail(j)
        w,p,d,h,z,first=replay(pts,0)
        check(z==-2+2j and len(pts)==(15 if j==24 else 14))
        check(min(q.imag-q.real for q in p)>=-1 and -1j not in p)
        check('0'+(W+W)[j:j+4]=='01010' and W[j-1]=='1')
        print('permanent',j,'cells',len(pts),'min y-x',min(q.imag-q.real for q in p))
    tests=0
    for n in [*range(61),103,104,121,256,602,9977,20001]:
        a=straight(n);s=expand(a)
        w,p,d,h,_,first=replay(s,n)
        check(h==a['phase'] and len(s)==len(set(s))==a['mass'])
        check(all(complex(*v)in first for v in s)and profile(w)[0][6]==n)
        if n<2:check(profile(w)[0][5]==n)
        tests+=1
    print('literal tests',tests,'huge mass',answer(10**30)['minimum_cap'])
    print('PASS')

if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('n',type=int,nargs='?')
    a.add_argument('--sites',action='store_true',help='expand the whole line explicitly')
    a.add_argument('--verify',action='store_true')
    v=a.parse_args()
    if v.verify:verify()
    if v.n is not None:
        p=answer(v.n)
        if v.sites:
            d=p.get('all',p.get('from6'))
            d['sites']=expand(d)
        print(json.dumps(p))
    elif not v.verify:a.error('target n or --verify is required')
