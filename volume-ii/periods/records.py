"""Reproduce the two overlapping record projections. No third-party packages.

Run from this directory. Optional argument: path to the first-stage compact-eight
directory. The generator never writes to that directory.
"""
from collections import Counter
from hashlib import sha256
from os.path import commonprefix
from pathlib import Path
import sys

sys.dont_write_bytecode = True
stage = Path(sys.argv[1] if len(sys.argv)>1 else
             '../../research/advance/compact-eight').resolve()
sys.path.insert(0,str(stage))
from front_check import W, STEP, walk, check, projection, past, futures, STANDARD

V='0000111101'
U='00001000011110100001'

def fresh(w):
    x=y=h=0
    first,last={},{}
    for b in w:
        if last.get((x,y))==b:return None
        if (x,y) not in first and b=='1' and (x+y>=0 or (x,y)==(0,-1)):
            return None
        first.setdefault((x,y),b)
        last[x,y]=b
        x,y,h=walk(x,y,h,b)
    return first

def save(name,rows,digest):
    data=''.join(r+'\n' for r in rows).encode('ascii')
    check(sha256(data).hexdigest()==digest)
    Path(name).write_bytes(data)
    print(name,len(rows),digest)

def offsets(pre,w,delta):
    x=y=h=0
    for b in reversed(pre):
        u,v=STEP[h]
        x-=u;y-=v
        h=(h-1+2*int(b))%4
    ans={}
    for n,b in enumerate(pre+w,-len(pre)):
        ans[n]=(x+y+delta,(x-y)//2,b,h)
        x,y,h=walk(x,y,h,b)
    return ans

def main():
    forced=[w for w,f in futures(20) if past(w,f,17)]
    check(forced==[U,'00001111010000100001'])
    test=projection()
    future=dict(futures(62))
    check(set(future)&STANDARD=={(W+W)[55:117]})
    heads=sorted(w for w,f in future.items() if w not in STANDARD and past(w,f,25,test))
    check(len(heads)==316 and all(w.startswith(U) for w in heads))
    check(all(max(s for s,_,_,_ in offsets('',w+'0',0).values())<2 for w in heads))
    save('heads-certified.txt',heads,'636bd0debf9f9fe42e84faabfac7b6ccb7338daf60fd35340333303e8fe81653')
    rows=[]
    for i,w in enumerate(heads):
        histories=[]
        past(w,future[w],45,test,histories)
        rows.extend((i,u) for u in sorted(histories))
    save('histories.txt',[f'{i} {u}' for i,u in rows],
         '60191504ca1c4e8af20695ff364e0d1f777cc6a2a7815ce409d4cb49b83df2f3')
    fromU={(i,u[:-10]) for i,u in rows if u.endswith(V)}
    check(len(fromU)==6229)
    fromV=set()
    nine=[]
    for i,h in enumerate(heads):
        w=V+h
        f=fresh(w)
        if f is None or not past(w,f,9,test):continue
        nine.append(i)
        histories=[]
        past(w,f,35,test,histories)
        fromV.update((i,u) for u in histories)
    check(nine==list(range(45,56)))
    pairs=sorted(fromU&fromV)
    ids=set(i for i,w in pairs)
    before=commonprefix([u[::-1] for i,u in pairs])[::-1]
    after=commonprefix([V+heads[i] for i in ids])
    check(len(pairs)==460 and len(set(w for i,w in pairs))==54)
    check(ids==set(range(45,56)) and before=='100001001' and len(after)==57)
    print('U projection',len(fromU),'V projection',len(fromV),'both',len(pairs))
    print('V common',before,after)
    print('by head',sorted(Counter(i for i,u in pairs).items()))
    save('V35.txt',[f'{i} {u}' for i,u in pairs],
         '5e2678779678d94960d684e70fadfaa97bbb4636e60e42f28835c2198a3ccd58')
    # Positions are (level, lateral index, bit, heading).
    a=offsets('',U,0)
    for i,z in {1:(1,0,'0',1),2:(0,1,'0',2),7:(1,-1,'0',1),
                12:(0,0,'1',0),17:(1,-2,'0',1)}.items():
        check(a[i]==z)
    u=offsets('',U,2)
    for i,z in {5:(1,-1,'0',3),15:(1,-2,'0',3)}.items():check(u[i]==z)
    v=offsets(before,after,2)
    for i,z in {-8:(0,1,'0',0),-7:(1,1,'0',1),-2:(0,0,'0',0),
                -1:(1,0,'1',1),5:(1,-1,'1',3),6:(0,0,'1',2),
                10:(4,0,'0',0),31:(1,-2,'1',3),32:(0,-1,'1',2)}.items():
        check(v[i]==z)
    # For direct j=3 all heads revisit K_1 (index -2 in the next frame).
    check(all((0,-2) in {(s,j) for s,j,c,h in offsets('',w,2).values()} for w in heads))
    for i in range(45,56):
        v=offsets(before,V+heads[i],2)
        check(all(v[k][:2]!=(0,-1) for k in range(32)))
        check(all(v[k][:2]!=(1,-2) for k in range(31)))
    print('positions verified')

if __name__=='__main__':main()
