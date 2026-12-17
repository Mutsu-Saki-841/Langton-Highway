"""Direct Cartesian replays, one base witness per nonempty parent
where a concrete witness costs at most the selected simulation budget.
This is separate from the exhaustive certificate arithmetic.
"""
import argparse,sys,hashlib
from pathlib import Path
from minimum import Inverse,Table,ROOT,REPO,need
sys.path.insert(0,str(ROOT.parent/'peaks'))
import players

def examples(a):
    v=Inverse(a.advance,a.table)
    cases=[];fresh=0;known=0;first=0;skip=0
    for k,(r,b,p) in enumerate(v.table.targets):
        rows=v.table.cases[k]
        if not rows:continue
        offered=sorted({(h,e) for h,l,j,u,d,e,w in rows})
        f=next(((t,e) for t,e in offered if e<=a.cap),None)
        if f is None:skip+=1;continue
        t,e=f;val=b+p*t
        hit=v.table.search(k,t)
        need(hit['entry']==e)
        new=v.old.supplements.witness(r,val) is None
        if not t:
            first+=1
            if new:fresh+=1
            else:known+=1
        sites=tuple(i for pair in hit['sites'] for i in pair)
        cases.append((k,r,val,sites,e,int(new),t))
    print("parents replayed",len(cases),"over cap",skip,"first terms",first,
          "new first terms",fresh,"known first terms",known,flush=True)
    return cases
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exe',type=Path)
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--table',type=Path,default=ROOT)
    p.add_argument('--cap',type=int,default=6000000)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if not Table(a.advance,a.table).complete:print("PARTIAL.")
    rows=examples(a)
    qs=[(z,e,(w,5,9,21)) for i,w,n,z,e,new,t in rows]
    res,stats,ck=players.run(a.exe,qs)
    raw=b'parent index r n new x1 y1 x2 y2 x3 y3 E steps dx dy N5 N9 N21\n'
    for (i,w,n,z,e,new,t),(entry,total,dx,dy,q,y,h,v) in zip(rows,res,strict=True):
        need(n==q and e==entry and y<=h<=v<=n<=e)
        raw+=(' '.join(map(str,(i,t,w,n,new,*z,e,total,dx,dy,y,h,v)))+'\n').encode('ascii')
    if a.out:a.out.write_bytes(raw)
    else:need(raw==(ROOT/'physical.txt').read_bytes().replace(b'\r\n',b'\n'))
    print(stats,ck)
    print("audit table",hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
