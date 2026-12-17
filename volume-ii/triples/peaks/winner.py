"""Evaluate the candidate maximizers for any R>=476 and r>=5.
Only four.txt and G.txt are required here. Exclusion needs sharp.py
and the full cover. No extrapolation from a sample of radii.
"""
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).parent
CHECK={'four.txt':('ABCD','6cfe084a5c26755108ef23e6790f063906fce91fb5eb5afc1fa711468a579490'),
       'G.txt':('G','6fff33cb70ea91c729700640e25513aa3611bd8768f4d0249ca8742706860c08')}
def need(v,*x):
    if not v:raise ValueError(x)
def read(name):
    kinds,HASH=CHECK[name]
    FILE=ROOT/name
    data=FILE.read_bytes().replace(b'\r\n',b'\n')
    need(hashlib.sha256(data).hexdigest()==HASH)
    lines=iter(data.splitlines());tbl={}
    for kind in kinds:
        k,*small=next(lines).split();small=tuple(map(int,small))
        need(k.decode()==kind and len(small)==90)
        _,*row=next(lines).split()
        it=iter(map(int,row))
        _,b,c,d,_,_,_,e,g,_,_,p,_,_=(next(it) for j in range(14))
        fixed=[next(it) for i in range(next(it))]
        active=[tuple(next(it) for j in range(4)) for i in range(next(it))]
        wheel=[next(it) for i in range(next(it))]
        need(next(it)==next(it)==0 and next(it,None) is None)
        need(all(t==u==0 for h,v,t,u in active))
        tbl[kind]=(small,e,g,p,fixed,active,wheel)
    need(next(lines,None) is None)
    return tbl
TABLE={k:v for file in CHECK for k,v in read(file).items()}
def val(kind,n,r=None):
    need(n>=0)
    sm,e,g,p,fixed,active,wheel=TABLE[kind]
    if r is None:return e+n*g
    if r<=45:return sm[r-1]+n*sm[r+44]
    x=r-21
    return (e+n*g-sum(max(0,h-x) for h in fixed)
                   -sum(max(0,h+n*v-x) for h,v,t,u in active)
                   -n*sum(max(0,h-x) for h in wheel))
def coordinates(k,n):
    x={'G':[-399,-380,-378,-389,-21,38],
       'A':[-471,-452,-450,-473,15,-24],
       'C':[-299,-274,-476,-84,-243,140],
       'D':[-301,-276,-444,-120,-206,102]}[k]
    for j in range(4):x[j]-={'G':46,'A':46,'C':0,'D':2}[k]*n
    return list(zip(x[::2],x[1::2]))
def select(R,r=None):
    need(R>=476 and (r is None or r>=5))
    opt={'A':(R-473)//46,'G':(R-399)//46}
    if R<1411:opt={'C':0,'D':(R-444)//2,'G':opt['G']}
    rates={k:val(k,v,r) for k,v in opt.items()}
    h=max(rates.values())
    return h,{k:v for k,v in opt.items() if rates[k]==h}
def labels(R,r=None):
    h,selected=select(R,r)
    opts={k:(n,n) for k,n in selected.items()}
    if 'D' in selected and r is not None:
        # N_r(D_t) increases strictly until the last of the eight
        # growing runs reaches r-21, and is then constant.
        n=selected['D']
        lo=min(n,max(0,(r-21-3698+103)//104))
        opts['D']=(lo,n)
    return h,opts
def answer(R,r=None):
    h,chosen=labels(R,r)
    opts=[]
    for k,(lo,n) in chosen.items():
        if n==lo:opts.append(dict(family=k,parameter=n,sites=coordinates(k,n)))
        else:opts.append(dict(family=k,parameter=[lo,n],first=coordinates(k,lo),last=coordinates(k,n)))
    return dict(R=R,objective='E' if r is None else 'N_'+str(r),
                maximum=h,count=sum(hi-lo+1 for lo,hi in chosen.values()),maximizers=opts)
def support(kind,n):
    v=val(kind,n)
    yield v
    for h,b,_,_ in sorted(TABLE[kind][5],reverse=True):
        v-=h+b*n
        yield v
def threshold(k,delta):
    return 1472*k-55600-24012*delta
def verify():
    # For r>=364 only the long runs remain. G's first four support
    # intercepts exceed the corresponding A intercepts. Compare G4 to A3.
    for k,l in (('A',3),('G',4)):
        _,_,_,_,fixed,active,wheel=TABLE[k]
        need(len(active)==l and max(fixed+wheel)<=343)
        need(all(h>343 and g==2392 for h,g,_,_ in active))
    rows=[]
    for delta in (1,2):
        start=22-delta
        for j in [start,start+1]:
            a=list(support('A',j));g=list(support('G',j+delta))
            gap=[x-y for x,y in zip(g,a)]
            need(min(gap)>0 and a[3]-g[4]+21==threshold(j,delta))
            need(threshold(j,delta)<min(h for h,*_ in TABLE['A'][5])+2392*j+21)
            if j==start:bare=gap
            else:need(all(x-y==920 for x,y in zip(gap,bare)))
        need(1472<2392)
        need(val('G',delta,5)-val('A',0,5)==2015+604*delta)
        need(val('G',1,5)-val('G',0,5)==604 and val('A',1,5)-val('A',0,5)==603)
        # In this range every movable length exceeds r-21, even at k=0.
        group=[]
        for r in range(6,365):
            diff=lambda j:val('A',j,r)-val('G',j+delta,r)
            c=-diff(0);s=diff(1)+c
            need(s>0 and c>0 and diff(2)==2*s-c)
            q,t=divmod(c,s)
            need(diff(q)<=0<diff(q+1) and ((t==0)==(diff(q)==0)))
            group.append((q,r))
            rows.append((delta,r,c,s,q,int(t==0)))
        low=min(group)[0];high=max(group)[0]
        print('delta',delta,'first k with some strict A',low+1,
              'first k strict A for 6..364',high+1,'first long tie k',
              (364-threshold(0,delta)+1471)//1472)
        for u in (low,high):
            l=[r for q,r in group if u==q]
            print(' k',u,'widths',l[0],l[-1],'count',len(l))
        for k in {start,low,low+1,high,high+1,10**30}:
            R=473+46*k+18*(delta-1)
            v=threshold(k,delta)
            for r in {364,max(364,v-1),max(364,v),max(364,v+1),52*R,100*R}:
                labels=set(select(R,r)[1])
                need(labels==({'A'} if r<v else {'G'} if r>v else {'A','G'}))
    print('short equality count',sum(r[-1] for r in rows))
    need(val('C',0,5)>max(val('G',21,5),val('A',20,5)))
    return rows
def main():
    import sys
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('R',nargs='?',type=int);p.add_argument('r',nargs='?',type=int)
    p.add_argument('--table',type=Path)
    a=p.parse_args()
    if a.R is not None:
        print(json.dumps(answer(a.R,a.r),ensure_ascii=False))
    else:
        rows=verify()
        if a.table:
            a.table.write_bytes(''.join(' '.join(map(str,r))+'\n' for r in rows).encode('ascii'))
if __name__=='__main__':main()
