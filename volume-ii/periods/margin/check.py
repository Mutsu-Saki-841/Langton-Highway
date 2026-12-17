"""Check the added rows and arithmetic for the 77-bound.
Default mode uses saved counts. Supply --raw for all four unfiltered tables.
Use --replay with a compiled both.cpp to test the actual joins.
"""
from pathlib import Path
from hashlib import sha256
import argparse
import re
import tempfile
import subprocess

HERE=Path(__file__).resolve().parent
PER=HERE.parent
specs=[
 ("AA",118,156,56,36066),("AA",158,166,62,273814),
 ("AA",168,174,66,1178309),("AA",176,182,70,5148640),
 ("BA",242,246,86,0),("BB",290,292,96,0),("BB",294,296,102,0)]
def need(ok,value):
    if not ok:raise ValueError(value)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',nargs=4,type=Path)
    p.add_argument('--replay',type=Path)
    a=p.parse_args()
    if a.replay and not a.raw:p.error('--replay needs four tables')
    expected=(HERE/'gaps.txt').read_text(encoding='ascii').strip().split('\n\n')
    need(len(expected)==len(specs),'blocks')
    total=0
    for i,(b,(mode,lo,hi,depth,hits))in enumerate(zip(expected,specs)):
        rows=b.strip().splitlines()
        vals=dict(re.findall(r'(\w+)=([-\w]+)',b))
        need(rows[0]==f'{mode}-{lo}-{hi}',rows)
        need(vals['mode']==mode and int(vals['base'])==lo and int(vals['limit'])==hi
             and int(vals['depth'])==depth and int(vals['hits'])==hits,vals)
        need(lo-depth>=62 and hi+72<450 and 45<=depth<=120 and
             depth+57<256 and int(vals['require'])<2**31,vals)
        if mode=='AA':
            total+=hits
            need(f'input {hits} ' in rows[-1] and rows[-1].endswith('overestimate 0'),rows)
            if a.raw:
                with a.raw[i].open('rb')as f:
                    h=sha256()
                    for buf in iter(lambda:f.read(1<<20),b''):h.update(buf)
                need('sha256 '+h.hexdigest() in rows,a.raw[i])
        else:need(not int(vals['colors']),b)
    print('raw direct rows',total,'hashes checked',bool(a.raw))
    saved=(HERE/'both.txt').read_text(encoding='ascii')
    counts=[tuple(map(int,row.split()))for row in saved.splitlines()[4:-1]]
    need(all(t<308 and t%2==0 and n and not k for t,n,k in counts),'counts')
    need(sum(n for _,n,k in counts)==3964649 and saved.endswith('pairs 3964649 compatible 0\n'),saved)
    if a.replay:
        with tempfile.TemporaryDirectory()as d:
            out=Path(d)/'compatible.txt'
            got=subprocess.run([str(a.replay.resolve()),str(out)]+[str(q.resolve()) for q in a.raw],
                               cwd=PER,check=True,capture_output=True,text=True)
            need(got.stdout==saved and out.stat().st_size==0,got.stdout)
    print('direct pairs',sum(n for _,n,k in counts),'independent replay',bool(a.replay))
    # Beyond r=1,2, the complete-block slack is invariant under r -> r+2.
    for r in [1,2]:
        def cost(j):return 248+244+308*((j-1)//2)+124*(1-j%2)
        need(cost(r)>=154*(r+2) and cost(r+2)==cost(r)+308,r)
    need(154-10>=154-124+308-244,'initial string')
    # Safe lower lengths using only the first four unconditional bounds.
    delay=[0,10,38,68,114]
    debit=[154*i-(i//4*114+delay[i%4]) for i in range(9)]
    need([max(debit[:i+1]) for i in (2,4,8)]==[270,502,1004],debit)
    need(144+270+502<=12*77 and 144+1004<=15*77,'rounding')
    print('block and endpoint arithmetic checked, conditional on the spacing lemmas')
if __name__=='__main__':main()
