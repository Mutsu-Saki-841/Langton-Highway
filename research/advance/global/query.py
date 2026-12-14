"""Exact M_r(B), one maximizing placement and the threshold of X_B.

Use Python >=3.10 (standard library). No simulation is performed at query time.
    python -B advance/global/query.py 280 10
    python -B advance/global/query.py 3823 55981
    python -B advance/global/query.py --threshold 1000000000000000000
"""
from __future__ import annotations
import argparse, csv, json, sys
from pathlib import Path
from bisect import bisect_left,bisect_right
from envelope import Profile
HERE=Path(__file__).resolve().parent

def csvdata(file,header=False):
    with file.open('r',encoding='ascii',newline='') as handle:
        it=csv.reader(handle)
        if header:next(it)
        for row in it:yield tuple(map(int,row))

COEF={r:(d,c) for r,d,g,v,c,*_ in csvdata(HERE.parent/'strips'/'budget-coefficients.csv',True)}

def X(B):
    return (0x453A,425-2*B,454-2*B,0)

def A(B,r):
    if B<225 or r<5:raise ValueError('X requires budget >=225, length >=5')
    if r==5:return B
    if r>=104:return min(220*B-37653,116*B+r-14489)
    d,c=COEF[r]
    return d*B+c

def cap(v,r):
    """Largest integer B making A(B,r) <= v, without enforcing B>=225."""
    if r>=104:return max((v+37653)//220,(v-r+14489)//116)
    d,c=COEF[r]
    return (v-c)//d

def point(key,r):
    m,x,y,n=key
    if n<0:
        # Every growing standard match has length >=20 at n=4 and
        # gains at least 104 at each further step.
        n=4+max(0,(r-21+103)//104)
    return (m,x-2*n,y-2*n)

def show(v,f,key,r,what='finite comparison'):
    m,x,y=point(key,r)
    return {'value':v,'N5':f,'mask':f'0x{m:04X}','x':x,'y':y,'case':what}

class Table:
    def __init__(self,source=HERE/'data',mini=False):
        self.low={f:k for f,*k in csvdata(source/'low.csv',True)}
        self.short={r:[] for r in range(6,20)}
        for f,r,v,*key in csvdata(source/'short.csv',True):
            self.short[r].append((f,v,tuple(key)))
        self.items=[Profile.parse(rest) for i,*rest in csvdata(source/'profiles.csv')]
        self.levels=[]
        self.ids=[]
        for f,*data in csvdata(source/'index.csv'):
            self.levels.append(f)
            self.ids.append(list(zip(data[::2],data[1::2])))
        if not mini and (self.levels[0]!=0 or len(self.low)!=225):
            raise ValueError('incomplete production data')
    def residual(self,B,r):
        """Maximum over the retained domain after reserving the growth rays
        and the sixty early X_b. Includes the isolated j=7 long point."""
        if r<6:raise ValueError('residual starts at length 6')
        if r<20:
            rows=self.short[r]
            i=bisect_left(rows,(B+1,))-1
            if i<0:raise ValueError('incomplete short table')
            f,v,key=rows[i]
        else:
            k=bisect_right(self.levels,B)-1
            if k<0:raise ValueError('incomplete length table')
            deck=self.ids[k]
            uid=deck[bisect_left(deck,(r+1,))-1][1]
            c=self.items[uid];f=c.f;key=c.key;v=c.eval(r)
        return v,f,key
    def query(self,B,r,explicit=True):
        if B<0 or r<1:raise ValueError('nonnegative budget and positive length required')
        result=self._query(B,r,explicit)
        return {'budget':B,'r':r,**result}
    def _query(self,B,r,explicit):
        if r<=4:return show(0,0,self.low[0],r,'all feasible placements')
        if r==5:return show(B,B,self.low[B] if B<225 else X(B),r,'exact cost')
        if explicit and B>=3823 and r>=104:
            diff=5*r-116*B+163567
            if diff<0:return show(A(B,r),B,X(B),r,'unique X')
            n=max(0,(r-1888+103)//104)
            q=show(6*r+149078,3823,(0x597F,-140,-123,n),r,'Y ray' if diff else 'X and Y ray')
            q.update(minimum_Y_index=n,all_Y_indices_from_minimum=True)
            if diff==0:q['also_X']=show(A(B,r),B,X(B),r,'X')
            return q
        h,f,key=self.residual(B,r)
        if B>=225:
            x=A(B,r)
            if h<x:return show(x,B,X(B),r,'unique X')
            if h==x:
                z=show(x,B,X(B),r,'X and at least one other')
                z['example_tie']=show(h,f,key,r)
                return z
        return show(h,f,key,r,'one optimizer')
    def threshold(self,r,unique=True):
        if r<6:raise ValueError('the unique X threshold starts with r=6')
        # One independently proved branch gives the entire infinite tail.
        strict=int(not unique)
        if r>=55981:
            return (5*r+163567-strict)//116+1
        last=224
        deck=self.short[r] if r<20 else ((c.f,c.eval(r),c.key) for c in self.items)
        for f,v,k in deck:
            bad=cap(v-strict,r)
            if bad>=f:last=max(last,bad)
        return last+1

def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('B',type=int,nargs='?')
    p.add_argument('r',type=int,nargs='?')
    p.add_argument('--threshold',type=int,metavar='R')
    p.add_argument('--replay',action='store_true',help='check the returned witness via the original placement evaluator')
    args=p.parse_args()
    t=Table()
    if args.threshold is not None:
        r=args.threshold
        out={'r':r,'value_threshold':t.threshold(r,False),'unique_X_threshold':t.threshold(r)}
    else:
        if args.B is None or args.r is None:p.error('supply B r or --threshold r')
        out=t.query(args.B,args.r)
        if args.replay:
            sys.path.insert(0,str(HERE.parents[1]/'tools'))
            from placement import query as replay
            t=replay(int(out['mask'],16),out['x'],out['y'],lengths=[args.r])
            if (t['N5'],t['N'+str(args.r)])!=(out['N5'],out['value']):
                raise ArithmeticError('witness replay disagrees')
            out['replayed']=True
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    # Trusted offline CLI. Do not change the conversion policy on import.
    import sys
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    cli()
