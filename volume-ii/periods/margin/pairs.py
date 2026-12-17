"""Join two directly consecutive U-to-U intervals with consistent colours.

Run from periods. Inputs are disjoint filtered tables sorted by disjoint
length ranges. This counter intentionally gives the second history every
freedom except the 62-letter overlap and the first segment's known colours.
"""
from collections import Counter,defaultdict
from pathlib import Path
import argparse,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from joins import trace


def read(g,p):
    with p.open('r',encoding='ascii') as f:
        for l in f:
            a,b,d,w=l.split()
            a,b,d=map(int,(a,b,d))
            if not w.startswith(g[a]) or len(w)%2 or len(w)<124:raise ValueError(l)
            yield a,b,d,w


def valid(post,pre):
    return all(post.get(xy,0 if xy[0]+xy[1]>=-2 else c)==c for xy,c in pre.items())


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('inputs',nargs='+',type=Path)
    ap.add_argument('--min',type=int,default=308)
    ap.add_argument('--save',type=Path)
    a=ap.parse_args()
    g=Path('heads-certified.txt').read_text(encoding='ascii').splitlines()
    if len(g)!=316 or a.min<300:raise ValueError()
    left=defaultdict(list);right=defaultdict(list)
    roots=Counter();hits=Counter();allowed=Counter()
    for p in a.inputs:
        n=0
        for x,y,d,w in read(g,p):
            n+=1;size=len(w)
            if 2*size>=a.min:continue
            first,_,_=trace(w+g[y])
            _,post,z=trace(w,-1-d,d-1)
            if z!=(0,0,0):raise ValueError('wrong displacement')
            left[y].append((size,post,(x,y,d,w)))
            # Only for the second gap strictly shorter than the first.
            right[x].append((size,first,(x,y,d,w)))
        print(p.name,n,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
    out=a.save.open('w',encoding='ascii',newline='\n') if a.save else None
    def cost(l,r,post,pre):
        gap=len(l[3])+len(r[3]);hits[gap]+=1
        if not valid(post,pre):return
        allowed[gap]+=1
        if out:print(*l,*r,file=out)
    for p in a.inputs:
        for x,y,d,w in read(g,p):
            size=len(w)
            roots[size]+=1
            if size+124>=a.min:continue
            first=post=None
            for f,row,start in left[x]:
                if f>size or f+size>=a.min:continue
                if first is None:first=trace(w+g[y])[0]
                cost(start,(x,y,d,w),row,first)
            for f,row,stop in right[y]:
                if f>=size or f+size>=a.min:continue
                if post is None:
                    _,post,z=trace(w,-1-d,d-1)
                    if z!=(0,0,0):raise ValueError('bad displacement')
                cost((x,y,d,w),stop,post,row)
    if out:out.close()
    print('filter sizes',sorted(roots.items()))
    print('pairs by sum',sorted(hits.items()))
    print('matched',sum(hits.values()),'survived',sum(allowed.values()),sorted(allowed.items()))
    if allowed:raise SystemExit(2)


if __name__=='__main__':main()
