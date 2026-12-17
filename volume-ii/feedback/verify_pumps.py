"""Independent regression checks of the infinite strip argument.

The sample includes both signs, both axes, differently sized extensions,
reverse collisions, phase-specific residues, and short second insertions.
Numerical tests supplement the all-parameter proof; they cannot replace it.
"""
from collections import Counter
import sys
from pristine import I,SHIFT,W,add,check,clean_tail
from slabs import execute, exits, generate, residues, coord, STRIDES
from two_more import diagonal,near


def copy_affine(q,spec,u):
    result=[q]
    for i,(axis,L,*_) in enumerate(spec):
        s=coord(axis,q)
        offsets=range(u[i]+1) if L<=s<L+4 else ([u[i]] if s>=L+4 else [0])
        result=[add(p,STRIDES[axis],n) for p in result for n in offsets]
    return result


def run(seed,n):
    board=set(seed)
    p,h=(0,0),0
    count=Counter()
    for t in range(n):
        count[p]+=1
        h=(h+(-1 if p in board else 1))%4
        board.symmetric_difference_update([p])
        p=add(p,SHIFT[h])
    check(clean_tail(board,p,h),"terminal after extension",p,h)
    return count,p,h


def tests(out,patterns):
    for j in generate(out):
        a,b,n,m,_,_=j
        if (a,b) in {(0,0),(0,1),(1,1),(1,3),(2,5),(4,1),(10,1),(11,2),(20,0),(21,1)}:
            yield j,set()
            if (a,b,m)==(1,1,256):
                for p in patterns:
                    yield j,p
    for j in next(diagonal(out)):
        a,b,n,m,_,_=j
        if n-m in (-127,-10,-1,0,1,10,127) and b in (1,10):
            yield j,patterns[(n-m)%12]
    for k,jobs in enumerate(near(out)):
        if k%5==0 or k==1:
            for i in (0,len(jobs)//2,len(jobs)-1):
                yield jobs[i],patterns[i%12]


def main(exe):
    out=exits()
    patterns,union=residues()
    items=list(tests(out,patterns))
    rows=execute(exe,items,union)
    hist=Counter()
    steps=0
    for i,t,n,x,y,h,f,g,w1,w2,overlap in rows:
        job,ds=items[i]
        a,b,na,mb,spec,pair=job
        u=[i%5+1,2+i%3]
        old=I^ds|set(pair)
        new={z for q in old for z in copy_affine(q,spec,u)}
        check(len(old)==len(new))
        oldv,last,he=run(old,n)
        check(last==(x,y) and he==h)
        expected=Counter()
        for q,value in oldv.items():
            for z in copy_affine(q,spec,u):
                expected[z]+=value
        stop=n+104*(w1*u[0]+w2*u[1])
        actual,p,h2=run(new,stop)
        check(h2==h and copy_affine((x,y),spec,u)==[p])
        check(expected==actual,"visit multiplicity",i)
        steps+=stop+n
        hist[(w1,w2)]+=1
    print("Independent numerical strip extensions",len(items),"steps",steps)
    print("crossings",sorted(hist.items()))


if __name__=="__main__":
    main(sys.argv[1])
