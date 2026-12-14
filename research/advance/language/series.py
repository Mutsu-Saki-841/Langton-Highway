"""Exact counting of physically realizable k-legal words and two related series.

Use --build DIR with series10.csv, series12.csv from count.cpp (up to
4700). The default checks are integer checks of the stored numerators
plus independent combinatorial checks. No third-party module required.
"""
import argparse
import csv
import json
from pathlib import Path
from math import comb, lcm
from collections import Counter
from functools import lru_cache
from ten import factors, W, physical_words, digraph, components, require, run, Graph, rotor, A, B, T, step, replay, legal
from extent import past, after

HERE=Path(__file__).resolve().parent
DATA=HERE/'counts.json'
D=[24,104,28,56,56]
KEYS=['physical','minimal','return']
LIMIT=4700
HUGE=10**100


def trim(a):
    b=list(a)
    while b and b[-1]==0:b.pop()
    return b


def mul(a,p):
    v=list(a)
    for d in p:
        w=v+[0]*d
        for i,x in enumerate(v):
            w[i+d]-=x
        v=w
    return trim(v)


def expand(a,p,n):
    v=list(a[:n+1])+[0]*max(0,n+1-len(a))
    for d in p:
        for i in range(d,n+1):
            v[i]+=v[i-d]
    return v


def divide(a,b):
    require(abs(b[-1])==1)
    v=list(a)
    q=[0]*(len(v)-len(b)+1)
    for i in reversed(range(len(q))):
        q[i]=v[i+len(b)-1]//b[-1]
        for j,c in enumerate(b):v[i+j]-=q[i]*c
    return trim(q),trim(v)


def quotient(a,b):
    q,r=divide(a,b)
    require(not r)
    return q


def poles(p,d):
    cyclo={}
    tab={}
    for j in range(1,max(d)+1):
        u=mul([1],[j])
        for i,v in cyclo.items():
            if j%i==0:u=quotient(u,v)
        cyclo[j]=u
        e=sum(x%j==0 for x in d)
        v=p
        while e:
            v,r=divide(v,u)
            if r:break
            e-=1
        if e:tab[j]=e
    return tab


def small():
    # For n<k, use all physical binary strings. Count the actual
    # returns among these words, even if their very short k-test is empty.
    data=[]
    for n in range(21):
        z=r=0
        for w in physical_words(21,n):
            z+=1
            if n<=1 or n%4!=1:continue
            visits=[i for i,x,y,c in run(w) if x==0 and y==0]
            r+=bool(visits==[0,n-1])
        data.append([z,r])
    return data


def read_table(folder,k):
    rows=list(csv.reader((folder/f'series{k}.csv').read_text(encoding='utf-8-sig').splitlines()))
    require(rows.pop(0)==['length','count','obstructions','returns'])
    t=[tuple(map(int,r)) for r in rows]
    require([z[0] for z in t]==list(range(k,len(t)+k)) and len(t)+k>LIMIT)
    return t


def high_table(k,m):
    edges=set(physical_words(k,m))
    out,rev=digraph(edges)
    # Even a (m-1)-word can be isolated. Start the matrix sequence
    # at length m, after counting shorter input lengths directly.
    v=[sum(1 for _ in physical_words(k,n)) for n in range(k,m)]
    d={z:1 for z in out}
    for _ in range(len(out)+32):
        d={z:sum(d[t] for t in rev[z]) for z in out}
        v.append(sum(d.values()))
    if k==13:
        require(len(out)==862 and len(edges)==865)
        require(all(v[i+28]-v[i]==165 for i in range(m-k,len(v)-28)))
        require(v[m-k-1+28]-v[m-k-1]!=165)
        print('13-legal graph',len(out),len(edges),'delta 28 = 165 from n = 177')
        return v[:177-k+28]
    require(len(out)==123)
    require(v[125-k]!=107 and all(x==107 for x in v[126-k:]))
    print('14-legal graph',len(out),len(edges),'constant 107 from n = 126')
    return v[:127-k]


def build(folder):
    s=small()
    data={'small':s}
    for k in (10,12):
        table=read_table(folder,k)
        data[str(k)]={}
        for idx,key in enumerate(KEYS):
            v=[(row[0] if idx==0 else row[1] if idx==2 else 0) for row in s[:k]]
            v.extend(row[idx+1] for row in table)
            a=trim(mul(v,D)[:LIMIT+1])
            require(len(a)<507)
            if idx:
                a=quotient(a,mul([1],[24,104,28]))
            require(expand(a,D if not idx else [56,56],len(v)-1)==v)
            data[str(k)][key]=a
            print(k,key,'terms',len(v),'last',v[-1],'numerator degree',len(a)-1)
        print('validation total',sum(row[1]for row in table))
    for k in (13,14):
        data[str(k)]=high_table(k,177 if k==13 else 117)
    DATA.write_text(json.dumps(data,ensure_ascii=True,separators=(',',':'))+'\n',encoding='ascii')


@lru_cache(None)
def polynomial_samples(p,d):
    period=2184 if len(d)>2 else 56
    degree=3 if len(d)>2 else 1
    origin=len(p)-sum(d)
    require(origin>0)
    sample=expand(p,d,origin+(degree+1)*period)
    return origin,period,degree,sample


def evaluate(p,d,n):
    a,r,e,t=polynomial_samples(tuple(p),tuple(d))
    if n<len(t):return t[n]
    q,i=divmod(n-a,r)
    v=[t[a+i+j*r] for j in range(e+1)]
    value=0
    for j in range(e+1):
        value+=v[0]*comb(q,j)
        v=[y-x for x,y in zip(v,v[1:])]
    return value


def answer(data,k,n,kind='physical'):
    if k<10 or n<0:
        raise ValueError('Use k >= 10, n >= 0.')
    if kind!='physical' and not (10<=k<=12 and n>=k):
        raise ValueError('For minimal obstructions and return words use 10 <= k <= 12 and n >= k.')
    if k<=12:
        t=data['12' if k==12 else '10'][kind]
        if k==11 and n<k:return data['small'][n][0]
        return evaluate(t,D if kind=='physical' else [56,56],n)
    if n<k:
        if n<=20:return data['small'][n][0]
        raise ValueError('For k > 21 use n >= k or n <= 20. Intermediate lengths need unrestricted enumeration.')
    if k==13:
        if n<177:return data['13'][n-13]
        q,j=divmod(n-177,28)
        return data['13'][177-13+j]+165*q
    if k<=20:
        return data['14'][min(n,126)-14]
    return 104


def direct_observations(k,n):
    p=set(physical_words(k,n-1))
    bad=r=0
    good=factors(W,k)
    for w in p:
        for c in '01':
            v=w+c
            if v[-k:] not in good or v[1:] not in p:continue
            z=[j for j,x,y,b in run(v) if x==y==0]
            if z!=[0,n-1]:continue
            if v[0]==c:bad+=1
            else:r+=1
    return {'minimal':bad,'return':r}


def leading(k):
    g=Graph(k)
    tw,(d,t,w,m)=g.checks()
    left=Counter()
    for z,r,v in tw:
        a=rotor(z,T)
        b=rotor(d,W)
        h=g.arc(r,d)
        for pre in past(g,z):
            f=pre+a*30+v+h+b*20+m+A*24
            if replay(f):
                require(legal(f,k))
                left[len(f)%4]+=1
    right=Counter()
    for tail in after(g,step(A,149)):
        f=A*24+B+A*12+tail
        if replay(f):
            require(legal(f,k))
            right[len(f)%4]+=1
    classes=[sum(left[i]*right[(j-i)%4]for i in range(4))for j in range(4)]
    require([left[i]for i in range(4)]==[39,40,39,38])
    require([right[i]for i in range(4)]==[11,11,11,12])
    return classes


def verify(data,full=False):
    for k in [10]+list(range(14,20)):
        a=factors(W,k)
        require({v+c for v in a for c in '01' if (v+c)[1:] in a}==factors(W,k+1))
    require(len(factors(W,20))==104)
    require(all(replay(w) for w in factors(W,21)))
    for k in (10,12):
        for j,key in enumerate(KEYS):
            p=data[str(k)][key]
            d=D if not j else [56,56]
            tab=poles(p,d)
            period=lcm(*tab)
            degree=max(tab.values())-1
            origin=len(p)-sum(d)
            print(k,key,'least period',period,'degree',degree,'start',origin)
            require((period,degree)==((56,1)if j else (2184,3)))
            require(origin=={10:[235,190,178],12:[232,194,178]}[k][j])
            if not j:
                numer=[-sum(i*p[i]for i in range(r,len(p),4))for r in range(4)]
                require(numer==[56*x for x in [1756,1755,1754,1755]])
                if full:require(numer==[56*x for x in leading(k)])
            else:
                v=expand(p,d,origin+111)
                slopes={n%56:v[n+56]-v[n] for n in range(origin,origin+56) if v[n]!=v[n+56]}
                require(slopes==({25:2,29:5,37:1} if j==1 else {29:6}))
            v=expand(p,d,12000)
            for n in [0,k,177,180,499,930,9634,9999,12000]:
                require(evaluate(p,d,n)==v[n])
            # One query far beyond the replayed lengths.
            require(evaluate(p,d,HUGE)>=0)
        for n in (k,k+1,13,29,145,150,159,177,191,235):
            if n<k:continue
            require(answer(data,k,n)==sum(1 for _ in physical_words(k,n)))
            for s,v in direct_observations(k,n).items():
                if s in KEYS:require(answer(data,k,n,s)==v)
    if full:
        require(data['small']==small())
        for k in (13,14):
            require(data[str(k)]==high_table(k,177 if k==13 else 117))
    print('PASS')


def main():
    require(__debug__)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',type=Path)
    parser.add_argument('--at',type=int,nargs=2,metavar=('K','N'))
    parser.add_argument('--kind',choices=KEYS,default='physical')
    parser.add_argument('--full',action='store_true')
    args=parser.parse_args()
    if args.build:build(args.build)
    data=json.loads(DATA.read_text(encoding='ascii'))
    if args.at:
        k,n=args.at
        print(answer(data,k,n,args.kind))
    else:
        verify(data,args.full)

if __name__=='__main__':
    main()

