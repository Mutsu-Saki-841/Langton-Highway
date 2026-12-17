"""Fuse deterministic chains of physical k-windows. Standard library.
Coordinates in this checker are row (down), column (right)."""
from functools import lru_cache
from pathlib import Path
import argparse
from collections import Counter

W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
GRAMS={(W+W)[i:i+8] for i in range(104)}
# East, north, west, south
DIR=[(0,1),(-1,0),(0,-1),(1,0)]


@lru_cache(None)
def context(s,h):
    # Undo the last k steps. Older first colours are not needed. The
    # last read of each distinct point determines the present colour.
    r=c=0
    need={}
    for x in reversed(s):
        i,j=DIR[h]
        r-=i
        c-=j
        need.setdefault((r,c),2-int(x))
        h=(h+1-2*int(x))%4
    return need


def build(k):
    S=GRAMS
    for _ in range(8,k):
        S={s+t for s in S for t in '01' if s[-7:]+t in GRAMS
           and context(s,0).get((0,0),int(t)+1)==int(t)+1}
    # The eight-letter factors themselves are physical, since W is.
    options={s:tuple(t for t in '01' if s[-7:]+t in GRAMS
                     and context(s,0).get((0,0),int(t)+1)==int(t)+1) for s in S}
    branch=sorted(s for s in S if len(options[s])==2)
    assert W[-k:] in branch
    def chain(s,t):
        v=t
        w=s[1:]+t
        while len(options[w])==1:
            b=options[w][0]
            v+=b
            w=w[1:]+b
            if len(v)>40:raise RuntimeError('non-terminating or long forced chain')
        if not options[w]:raise RuntimeError('dead chain not supported at this k')
        return w,v
    return branch,{(s,t):chain(s,t) for s in branch for t in '01'}


def emit(k,special=True):
    branch,edge=build(k)
    heads=list(range(4)) if special else [0]
    out=[]
    A=out.append
    A(f'constexpr int K={k},KM=(1<<K)-1;')
    def name(s,h):return f'b_{int(s,2)}_{h if special else 0}'
    def params(s,h,decl=False):
        if special:g=''
        else:g=',int hd' if decl else f',(hd+{h})&3'
        return f'static void {name(s,h)}(int t,int z,int used{g})'
    for s in branch:
        for h in heads:
            A(params(s,h,True)+';')
    def offset(rc):
        r,c=rc
        if special:return f'(z+({r})*Q+({c}))'
        return f'(z+({r})*dr+({c})*dc)'
    for s in branch:
        for h in heads:
            A(params(s,h,True)+'{')
            A('  record(t-1,1,used);')
            A('  if(t>=L-40) fail(t);')
            if s==W[-k:]:
                A('  if(t>=768 && ends(t,used)) return;')
            if not special:A('  int dr=inc[(hd+3)&3],dc=inc[hd];')
            for bit in '01':
                w,v=edge[s,bit]
                A('  {')
                A('    int n=used;')
                rc=(0,0)
                g=h
                start=context(s,h)
                changed={}
                restore={}
                since=0
                dead=False
                for j,ch in enumerate(v):
                    val=1+int(ch)
                    pos=offset(rc)
                    known=changed.get(rc,start.get(rc))
                    if known is not None:
                        if known!=val:
                            if j>since:A(f'    record(t+{since},{j-since},n);')
                            dead=True
                            break
                        restore.setdefault(rc,str(known))
                    else:
                        old=f'o{j}'
                        A(f'    int {old}=cells[{pos}];')
                        if ch=='1':
                            cond=f'{old}==1 || (n==budget && !{old})'
                        else:
                            cond=f'{old}==2'
                        stop=f'record(t+{since},{j-since},n); ' if j>since else ''
                        A(f'    if({cond}) {{ {stop}goto bad_{bit}; }}')
                        if ch=='1':
                            if j>since:A(f'    record(t+{since},{j-since},n);')
                            since=j
                            A(f'    n+=!{old};')
                        restore[rc]=old
                    changed[rc]=3-val
                    g=(g-1+2*int(ch))%4
                    a,b=DIR[g];rc=(rc[0]+a,rc[1]+b)
                if dead:
                    A('  }')
                    A(f'  bad_{bit}:;')
                    continue
                for p,b in changed.items():
                    if restore[p]!=str(b):A(f'    cells[{offset(p)}]={b};')
                A(f'    std::memcpy(word+t,"{v}",{len(v)});')
                if len(v)>since+1:A(f'    record(t+{since},{len(v)-1-since},n);')
                extra='' if special else f',(hd+{g})&3'
                A(f'    {name(w,g)}(t+{len(v)},{offset(rc)},n{extra});')
                for p,b in changed.items():
                    if restore[p]!=str(b):A(f'    cells[{offset(p)}]={restore[p]};')
                A('  }')
                A(f'  bad_{bit}:;')
            A('}')
    A('static bool fused(int t,int z,int h,int k,int used){')
    A('switch(' + ('4*k+h' if special else 'k')+'){')
    for s in branch:
        for h in heads:
            ind=int(s,2)*(4 if special else 1)+h
            tail='' if special else ',h'
            A(f'case {ind}: {name(s,h)}(t,z,used{tail});return true;')
    A('default:return false;}}')
    return '\n'.join(out)+'\n',Counter(len(v) for w,v in edge.values())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('filename',type=Path)
    parser.add_argument('--k',type=int,default=8,choices=range(8,16))
    parser.add_argument('--generic',action='store_true')
    a=parser.parse_args()
    s,c=emit(a.k,not a.generic)
    a.filename.write_text(s,encoding='ascii',newline='\n')
    print('bits',a.k,'chains by length',dict(sorted(c.items())))
