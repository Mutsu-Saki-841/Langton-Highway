"""Rebuild the complete diagonal from the finite pair projections.

No three-site enumeration beyond the independent finite upper bounds
through 13221 is required. All comparisons with n>=211 use the fact
that three sites suffice there when n<=13221, or a positive one- or
two-site witness as specified below.
"""
from collections import defaultdict,Counter
from bisect import bisect_right
from array import array
from pathlib import Path
import argparse
from last import *
import pair_query as q
sys.path.insert(0,str(HERE.parent.parent/'prices'/'tiny'))
sys.path.insert(0,str(HERE.parent.parent/'prices'))
sys.path.insert(0,str(HERE.parent.parent/'spectrum'))
import tiny_lookup as tiny
from exact import records
from query import best as entry
from three import check

def segments(m,h):
    p,k=q.blocks()[m,h]
    return q.SEG.iter_unpack(memoryview(q.blob('segments'))[p:p+k*q.SEG.size])

def chart_check():
    shifts=q.motions(1)
    F={e%104:e-w[0][1]for i,e,a,b,f,w,_ in shifts if len(w)==1}
    check(len(shifts)==22 and F==SINGLE and min(COSTS)==END)
    check(all(max(f,default=0)<=222 and b==0 for i,e,a,b,f,w,z in shifts))
    two=[(e,w) for i,e,a,b,f,w,t in shifts if len(w)==2]
    check(two==[(75309,((1,3106),(1,3193)))] and 75309%208==13)
    check(75309-2*3193==68923 and 75309-3106-3193==69010)
    # All fixed one-site roots at widths >=3210 are already saturated.
    check(max(k for h in range(1,9)for b,j,k,i in segments(1,h))==3209)
    check(max(b for b,j,k,i in segments(1,0))==BOUND-1)
    by={}
    for i,e,a,b,f,w,t in q.motions(2):
        if b or len(w)!=1 or e-t<END or f:continue
        by[e%104]=min(e,by.get(e%104,10**7))
    check(len(by)==104 and max(by.values())==11808)
    print('one-site entry residues',len(F),'second ray',two)
    print('two-site base bound in every residue',max(by.values()))
    # Last exceptional two-site value in the small corner r>=222,n<=954.
    slopes=Counter()
    for h in range(1,9):
        for b,j,k,i in segments(2,h):
            t=max(222,j)
            if k>=t and b+h*t<=954:
                slopes[h]+=1
                check(h==1 and b>=345)
    check(slopes=={1:29})
    check(min(e-sum(max(0,t-790)for _,t in w)-sum(max(0,t-790)for t in f)
              for i,e,a,b,f,w,l in q.motions(2))>954)
    targets=set(map(int,(HERE.parent/'two.txt').read_text().split()))
    fixed={b for m in (1,2) for b,j,k,i in segments(m,0)if j<=105}
    check(len(targets)==3354 and targets<=fixed)
    print('uniform two-site targets with static row by width 105',len(targets))
    return shifts

def lambdas(shifts):
    # For widths at least 222, a static witness is available throughout
    # the middle region whenever the entry minimum is two.
    L=bytearray([2])*BOUND
    for n in range(955):L[n]=entry(n)['minimum']
    for b,j,k,i in segments(1,0):
        if b<955:check(L[b]==1)
        L[b]=1
    for i,e,a,b,f,w,t in shifts:
        for n in range(e,BOUND,104*len(w)):L[n]=1
    L[9977]=0
    static={b for b,j,k,i in segments(2,0)if j<=222}
    check(all(L[n]!=2 or n in static for n in range(211,13222)))
    check(all(L[n]==entry(n)['minimum']for n in range(211,18000)))
    check(max(L[211:])<=3 and all(n<=954 for n,m in enumerate(L)if m>=3))
    print('entry histogram',sorted(Counter(L).items()))
    return L

def through_221(L,D):
    # At masses 0,1,2 the physical projection is exact. Through 13221
    # a missing lower-mass realization for n>=211 means minimum three.
    for n in range(211):
        for r in range(5,n+22):
            if tiny.minimum(r,n)!=L[n]:D[n]=r+1
    fixed=[bytearray([3])*BOUND for _ in range(222-105)]
    for m in (2,1):
        top=13222 if m==2 else BOUND
        for h in range(9):
            for b,j,k,i in segments(m,h):
                if b+h*j>=top:continue
                end=min(k,221,(top-1-b)//h if h else 221)
                for r in range(j,end+1):
                    fixed[r-105][b+h*r]=m
    cells=bytearray([0])
    cells.extend(1 if not b else 2 for a,b,k in q.ENTRY.iter_unpack(q.blob('points')))
    relevant=[n for n in range(211,BOUND)if n<13222 or L[n]==1]
    for r in range(5,222):
        if r<11:
            costs=bytearray([3])*BOUND
            v=records(r)
            for m in (2,1):
                for n in v[m]:
                    if n<BOUND:costs[n]=m
            blank=(199,885,1718,2850,3794,4542)[r-5]
        elif r<105:
            costs=bytearray(cells[i]if i else 3 for i, in q.UINT.iter_unpack(q.early(r)[:4*BOUND]))
            blank=q.BLANK[min(r-11,len(q.BLANK)-1)]
        else:
            costs=fixed[r-105]
            blank=9977
        costs[blank]=0
        for n in relevant:
            if costs[n]!=L[n]:D[n]=r+1
    print('latest mismatch at width <=221, offset',min(n-D[n]+1 for n in range(211,BOUND)if D[n]>5))

def greater(L,D,shifts):
    # At an entry costing three we need only inspect the 29 surviving
    # increasing segments. No positive motion can matter below 790.
    for b,j,k,i in segments(2,1):
        for r in range(max(j,222),1+min(k,954-b)):
            n=r+b
            if L[n]==3:D[n]=max(D[n],r+1)
    # A one-site entry gives intervals of widths on which that same
    # mass can be obtained. Track the last uncovered width exactly.
    offers=defaultdict(list)
    def give(n,j,k):
        if n<211 or n>=BOUND or k<max(j,222):return
        if L[n]==1:offers[n].append((max(222,j),k))
        elif n<13222 and L[n]:
            check(L[n]==2 and k<BOUND,(n,j,k,L[n]))
            D[n]=max(D[n],k+1)
    INF=BOUND+200
    for b,j,k,i in segments(1,0):
        give(b,j,INF)
    for h in range(1,9):
        for b,j,k,i in segments(1,h):
            for r in range(max(222,j),k+1):give(b+r*h,r,r)
    for i,e,a,b,f,w,t in shifts:
        if len(w)==1:
            c=e-t
            for n in range(e,BOUND,104):give(n,n-c,INF)
            for n in range(c+222,BOUND):give(n,n-c,n-c)
        else:
            for v,n in enumerate(range(e,BOUND+87,208)):
                give(n,3193+104*v,INF)
                for r in range(3106+104*v,3193+104*v+1):
                    give(r+72116+104*v,r,r)
            for r in range(222,(BOUND-69010+1)//2):
                give(2*r+69010,r,r)
    for n in range(211,BOUND):
        if L[n]==1:
            last=INF
            for j,k in sorted(offers[n],reverse=True,key=lambda x:x[1]):
                if k<last:break
                last=min(last,j-1)
            check(last<INF,'no permanent endpoint')
            if last>=222:D[n]=last+1
        elif n>=13222:
            check(L[n]==2)
            D[n]=n-END+1

def changes(L,D):
    widths={};targets={}
    for n,r in enumerate(D):
        if r==5:continue
        d=n-r+1
        if d>=END:continue
        if d not in widths or widths[d][0]<r:widths[d]=r,n
        if d not in targets or targets[d][0]<n+1:targets[d]=n+1,r-1
    q,p=5,0
    wn=tr=-1
    rows=[]
    for d in sorted(widths):
        if widths[d][0]<=q and targets[d][0]<=p:continue
        if widths[d][0]>q:q,wn=widths[d]
        if targets[d][0]>p:p,tr=targets[d]
        rows.append((d,q,p,wn,tr))
    print('offset changes',len(rows),'last',rows[-1])
    for j,v in enumerate(rows):
        if j==0 or rows[j-1][1]!=v[1]:print(*v)
    return rows

def build(write=False):
    shifts=chart_check()
    L=lambdas(shifts);D=[5]*BOUND
    through_221(L,D)
    greater(L,D,shifts)
    rows=changes(L,D)
    aa=''.join(f'{n} {L[n]} {D[n]}\n'for n in range(BOUND)if n<13222 or L[n]==1).encode('ascii')
    bb=''.join(' '.join(map(str,v))+'\n' for v in rows).encode('ascii')
    if write:
        (HERE/'last.txt.gz').write_bytes(gzip.compress(aa,mtime=0))
        (HERE/'offsets.txt').write_bytes(bb)
    check(gzip.decompress((HERE/'last.txt.gz').read_bytes())==aa)
    check((HERE/'offsets.txt').read_bytes().replace(b'\r\n',b'\n')==bb)
    check(all(threshold(n)==(L[n],D[n])for n in range(BOUND)))
    check(threshold(106258)==(1,99) and eventual(106258)==(2,96247))
    check(max(n for n,r in enumerate(D)if r==5)==4283)
    print('finite-offset targets',sum(1 for n in range(BOUND) if D[n]>5 and n-D[n]+1<END))
    print('always equal',sum(1 for r in D if r==5),'last always equal',max(n for n,r in enumerate(D)if r==5))
    return L,D

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--write',action='store_true')
    build(a.parse_args().write)
    print('PASS')
