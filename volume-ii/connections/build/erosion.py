from replay import W,STEPS,step
from functools import lru_cache
from collections import Counter

inverse=W[::-1].translate(str.maketrans('10','01'))
legal={(inverse*2)[i:i+8] for i in range(104)}
prefixes={w[:i] for w in legal for i in range(1,9)}
def admits(white,heading,past,future):
    current={}; first={}
    def before(x,y,h,after,left):
        if not left: return True
        dx,dy=STEPS[h]
        z=x-dx,y-dy
        if white(*z): return False
        next_bit=first.get(z)
        for bit in (1-next_bit,) if next_bit is not None else (0,1):
            word=str(bit)+after
            if word[:8] not in legal: continue
            first[z]=bit
            if before(*z,(h-1+2*bit)%4,word,left-1): return True
            if next_bit is None: del first[z]
            else: first[z]=next_bit
        return False
    def after(x,y,h,word):
        if len(word)==future: return before(0,0,heading,word,past)
        z=x,y
        old=current.get(z)
        allowed=(old,) if old is not None else (0,) if white(*z) else (0,1)
        for bit in allowed:
            seq=word+str(bit)
            if seq[-8:] not in prefixes: continue
            if old is None: first[z]=bit
            current[z]=1-bit
            if after(*step(x,y,h,bit),seq): return True
            if old is None:
                del first[z]
                del current[z]
            else: current[z]=old
        return False
    return after(0,0,heading,'')

def process(xmax=10,past=12,future=16):
    profile=[x%2 for x in range(xmax+1)]
    seen=set()
    while True:
        key=tuple(y-profile[0] for y in profile)
        if key in seen: print('cycle',len(seen));break
        seen.add(key)
        bad=[]
        for x0,y0 in enumerate(profile):
            def white(x,y):
                d=x+y+x0
                return 0<=d<=xmax and y-x+y0<=profile[d]
            for h in (x0%2,x0%2+2):
                dx,dy=STEPS[h]
                if white(-dx,-dy): continue
                if admits(white,h,past,future):
                    bad.append((x0,h))
                    break
        print(profile,bad)
        if not bad: break
        for j,h in bad:profile[j]-=2
        if max(profile)-min(profile)>50: print('drifting');break

if __name__=='__main__':
    for v in [4,6,10]:
        process(v,16,20)
