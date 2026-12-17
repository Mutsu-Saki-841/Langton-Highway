"""Five white sites exclude an interior reverse arrival in the 8-language.

Only a short, finite physical record is checked. Uses standard Python.
"""
from replay import W,STEPS,step,check

STENCIL=((0,0),(0,1),(1,-1),(1,1),(2,0))


def count(stencil,past=12,future=16):
    inverse=W[::-1].translate(str.maketrans('10','01'))
    legal={(inverse*2)[i:i+8] for i in range(104)}
    prefixes={w[:i] for w in legal for i in range(1,9)}
    current={}
    first={}
    sols=[]
    nodes=[0,0]
    complete=0

    def visit_past(x,y,h,after,left):
        nodes[1]+=1
        if not left:
            sols.append(after)
            return
        dx,dy=STEPS[h]
        z=x-dx,y-dy
        if z in stencil:
            return
        next_bit=first.get(z)
        for bit in (1-next_bit,) if next_bit is not None else (0,1):
            word=str(bit)+after
            if word[:8] not in legal:
                continue
            first[z]=bit
            visit_past(*z,(h-1+2*bit)%4,word,left-1)
            if next_bit is None:
                del first[z]
            else:
                first[z]=next_bit

    def visit_future(x,y,h,word):
        nonlocal complete
        nodes[0]+=1
        if len(word)==future:
            complete+=1
            visit_past(0,0,0,word,past)
            return
        z=x,y
        old=current.get(z)
        allowed=(old,) if old is not None else (0,) if z in stencil else (0,1)
        for bit in allowed:
            seq=word+str(bit)
            if seq[-8:] not in prefixes:
                continue
            if old is None:
                first[z]=bit
            current[z]=1-bit
            visit_future(*step(x,y,h,bit),seq)
            if old is None:
                del first[z]
                del current[z]
            else:
                current[z]=old

    visit_future(0,0,0,'')
    print('stencil',tuple(stencil),'past',past,'future',future,'nodes',nodes,
          'futures',complete,'solutions',len(sols),'sample',sols[:1])
    return sols


if __name__=='__main__':
    check(not count(STENCIL),'reverse local obstruction failed')
    for z in STENCIL:
        check(bool(count(tuple(p for p in STENCIL if p!=z))),'unnecessary stencil site')
