"""Enumerate physical words, then test unbounded multiplicity using the cycles.

A possible finite walk prescribes the initial colour of every first-visited
site. Repeated visits to a site must alternate and that condition suffices.
No previous marker lists are used. Compare imfinn's MARKERS.md.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import csv
from cycles import read_words, W, ROOT, require

def physical(w):
    field={}
    x=y=d=0
    for b in w:
        cell=x,y
        if field.get(cell)==b:
            return False
        field[cell]=b
        d=(d+1-2*int(b))%4
        dx,dy=((0,1),(1,0),(0,-1),(-1,0))[d]
        x+=dx;y+=dy
    return True

def factors(word,r):
    return Counter((word+word)[j:j+r] for j in range(len(word)))

def enumerate_types(v,g):
    records=[]
    previous={''}
    for r in range(1,11):
        valid=set(factors(W,r))
        a,b=factors(v,r),factors(g,r)
        all_words={''.join(w) for w in product('01',repeat=r) if physical(w)}
        require(valid|set(a)|set(b)<=all_words,'nonphysical factor')
        for w in sorted(all_words-valid):
            records.append((r,w,int(w[1:] in previous and w[:-1] in previous),a[w],b[w]))
        previous=valid
    return records

def summary(rows,save=None):
    print('r   physical defects   V   G   either   markers(V)   markers(G)')
    for r in range(5,11):
        part=[row for row in rows if row[0]==r]
        hist=Counter((bool(a),bool(b)) for _,_,_,a,b in part)
        small=[row for row in part if row[2]]
        print(r,len(part),sum(bool(z[3]) for z in part),sum(bool(z[4]) for z in part),
              len(part)-hist[False,False],sum(bool(z[3]) for z in small),sum(bool(z[4]) for z in small))
    markers=[row for row in rows if row[2]]
    require(len(markers)==36 and sum(bool(z[3]) for z in markers)==17 and
            all(z[4] for z in markers),'marker counts')
    tens=[row for row in rows if row[0]==10]
    hist=Counter((bool(a),bool(b)) for _,_,_,a,b in tens)
    require(hist=={(True,False):2,(False,True):258,(True,True):44,(False,False):60},
            'ten-bit words')
    require(sum(z[3] for z in tens)==47 and sum(z[4] for z in tens)==1324,'multiplicities')
    print('Ten-bit words unique to the short cycle:',*[w for _,w,_,a,b in tens if a and not b])
    if save:
        with save.open('w',encoding='ascii',newline='') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(['length','bits','minimal','reverse116','wave2752'])
            writer.writerows(rows)
    return hist

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=ROOT/'data',help='folder of cyclic words')
    p.add_argument('--save',action='store_true',help='write factor-types.csv')
    args=p.parse_args()
    summary(enumerate_types(*read_words(args.out)),args.out/'factor-types.csv' if args.save else None)
