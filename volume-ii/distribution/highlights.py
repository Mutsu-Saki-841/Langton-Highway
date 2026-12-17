"""Reader-facing numerical checks for Chapters 10, 13, 14 and 50.

No external package. The inverse query needs the Volume I inputs in the series root.
These are checks on finite witnesses and final tables. They neither rebuild
the parameter cover nor replace the proofs of the upper bounds.
"""
from ast import literal_eval
import gzip
from hashlib import sha256
from math import gcd
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1]
PEAKS = BASE/"triples/peaks"
SPEC = BASE/"triples/spectrum"


def need(ok, *where):
    if not ok:
        raise ValueError(where)


def check_stairs():
    # Reproduce lower witnesses by integer walks, not by evaluating the chart.
    proc = subprocess.run([sys.executable,"-I","-B",str(PEAKS/"entry_examples.py")],
                          check=True, text=True, capture_output=True, encoding="ascii")
    need(proc.stdout == (PEAKS/"entry_examples.txt").read_text(encoding="ascii"), "staircase")
    cart = (PEAKS/"cartcheck/full.txt").read_text(encoding="ascii")
    totals = literal_eval(re.search(r"^base\+units 1594958 totals (.*)$",cart,re.M)[1])
    need("range 0 3630 shards 3630 digest " in cart
         and cart.strip().endswith("FULL CARTESIAN REPLAY VERIFIED"), "Cartesian status")
    need([totals[k] for k in ("P","Q","A","active","steps")] ==
         [1320973,1013384,231337,273985,256796804594], "Cartesian fields")
    need(totals["P"]+totals["active"]==1594958, "base and units")
    print("Staircase: 43 exact witness times. Cartesian report: P + active = 1594958.")
    print("This is a readback of the Cartesian summary, not a rerun of all its walks.")


def check_progressions():
    tables = []
    for name in ('sites','hits'):
        h = sha256()
        table = set()
        end = False
        with gzip.open(SPEC/(name+'.txt.gz'),'rb') as f:
            header = f.readline()
            need(header.split()[0] == (b'full' if name=='sites' else b'input'), name,'header')
            h.update(header)
            for row in f:
                h.update(row)
                need(not end,name,'extra line after summary')
                if row.startswith(b'summary '):
                    need(name=='hits' and row.split()==
                         b'summary 231337 35589270 65606466 0 0 217580 33803'.split(),name,'footer')
                    end = True
                    continue
                parent, first, step = map(int,row.split()[:3])
                need(0 <= parent < 297 and 0 <= first < step,name,'residue')
                triple = (parent,first,step)
                need(triple not in table,name,'duplicate row',triple)
                table.add(triple)
        need(end == (name=='hits') and len(table)==217580
             and len({x[0] for x in table})==297, name,'size')
        tables.append(table)
        print(name,len(table),"decompressed SHA-256",h.hexdigest())
    need(tables[0]==tables[1],"progressions differ")
    print("All progression keys (parent, first, step) agree.")


def check_bounds():
    sys.path.insert(0,str(SPEC))
    from minimum import Inverse
    inv = Inverse()
    table = inv.table
    need(table.complete and len(table.targets)==297,"inverse table")
    extra = 0
    for k,(r,a,p) in enumerate(table.targets):
        need(0<=a<2*p and r>=5,"parent onset", k)
        if a>=p:
            need(any(h==step-1 for h,step,*_ in table.cases[k]),"index -1",k)
            extra += 1
        for s,b,q in table.targets[:k]:
            need((a-b)%gcd(p,q)!=0, "overlapping extended parents",k,r,s)
    need(extra==40,"negative indices",extra)
    print("Disjoint parents: 257 with no negative term, 40 checked at index -1.")
    for n, answer in [(210,4),(211,3),(7501,2),(7502,3),(2081845,3)]:
        F = int(any((n-a)%p==0 and all(((n-a)//p-h)%step for h,step,*_ in table.cases[k])
                    for k,(r,a,p) in enumerate(table.targets)))
        v = inv.uniform(n)
        need(F==0 and v['lower']==v['upper']==answer, "extension or U",n)
        print("n",n,"F",F,"U",answer)
    a = inv.construct(66,2081845)
    need(a['minimum_proved'] and a['mass']==3 and a['entry']==3374233 and
         a['sites']==[(-4,20),(-8305,8320),(-8293,8330)],'66-window retrieval')
    print('Target (66,2081845): three sites, entry 3374233.')
    s = subprocess.check_output([sys.executable,"-B","-S",str(SPEC/"separate.py"),
                                 "--verify",str(SPEC/"witnesses.txt")],text=True,encoding="utf8")
    for line in ["digits 634 witnesses 207 initial multiple / least 1",
                 "least onset of U, above-7501 discrepancies 7502 0"]:
        need(line in s.splitlines(),line)
        print(line)
    print("The two exceptional previous values and the period witnesses agree.")


if __name__=="__main__":
    need(not sys.flags.optimize and sys.version_info >= (3,11),"use Python 3.11+ without -O")
    check_stairs()
    check_progressions()
    check_bounds()
    print("HIGHLIGHTS PASS. Selected claims, witnesses and summary counts only.")
