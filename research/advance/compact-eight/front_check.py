"""Independent small checks for the fresh record and active-budget statements."""
from pathlib import Path
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from escape import W, STEP, check

LEGAL = {(W+W)[j:j+k] for j in range(104) for k in range(1,9)}
STANDARD = {(W+W)[j:j+62] for j in range(104)}
PATCH = [(x,y) for x in range(-3,3) for y in range(-3,3) if x+y < 0]


def walk(x,y,h,b):
    h = (h + (1 if b=="0" else -1)) % 4
    dx,dy = STEP[h]
    return x+dx,y+dy,h


def profile(s):
    x=y=h=0
    chain=[]
    last={}
    for b in s:
        check(last.get((x,y)) != b)
        last[x,y]=b
        chain.append(((x,y),int(b)))
        x,y,h=walk(x,y,h,b)
    now=0
    cost=[]
    known={}
    for q,b in reversed(chain):
        now+=b-known.get(q,0)
        known[q]=b
        cost.append(now)
    return cost[::-1]


def projection():
    base={p:1<<i for i,p in enumerate(PATCH)}
    ports=[]
    for x,y in PATCH:
        for h,(u,v) in enumerate(STEP):
            if (h-x-y)%2==0 and x+y<u+v and (x-u,y-v) not in base:
                ports.append((x,y,h))
    check(len(ports)==6)
    table=defaultdict(set)
    exterior={0}
    waiting=[0]
    while waiting:
        seed=waiting.pop()
        for x,y,h in ports:
            code=""
            state=seed
            while (x,y) in base:
                reached=table[x,y,h]
                reached.add(state)
                mask=base[x,y]
                code+=("1" if state&mask else "0")
                if code not in LEGAL:
                    break
                state^=mask
                x,y,h=walk(x,y,h,code[-1])
                code=code[-7:]
            else:
                if x+y<0 and state not in exterior:
                    exterior.add(state)
                    waiting.append(state)
    check(len(exterior)==262364)
    print("Outside masks",len(exterior),"inside views",len(table))

    @lru_cache(None)
    def feasible(v,m,a):
        candidates=table[v]
        free=(1<<21)-1-m
        if len(candidates) < 1<<free.bit_count():
            return any(value&m==a for value in candidates)
        sub=0
        while True:
            if a|sub in candidates:
                return True
            sub=(sub-free)&free
            if not sub:
                return False

    def test(x,y,h,first):
        for u,v in PATCH:
            if u+v!=x+y:
                continue
            dx=x-u
            m=a=0
            for (i,j),b in first.items():
                mask=base.get((i-dx,j+dx),0)
                m|=mask
                if b=="1":
                    a|=mask
            if not feasible((u,v,h),m,a):
                return False
        return True
    return test


def futures(limit):
    def rec(x,y,h,word,first,last):
        if len(word)==limit:
            yield word,first
            return
        for b in "01":
            if len(word)==5 and limit==62 and b=="1":
                continue
            if (("1"+word+b)[-8:] not in LEGAL or last.get((x,y))==b or
                (b=="1" and (x+y>=0 or (x,y)==(0,-1)) and (x,y) not in first)):
                continue
            add={(x,y):b}
            yield from rec(*walk(x,y,h,b),word+b,add|first,last|add)
    return rec(0,0,0,"",{},{})


def past(word,first,limit,test=None,collect=None):
    def rec(x,y,h,code,board,length,bits=""):
        if length==limit:
            if collect is not None:
                collect.append(bits)
            return True
        dx,dy=STEP[h]
        x,y=x-dx,y-dy
        if x+y>=0:
            return False
        found=False
        for b in "01":
            if (b+code not in LEGAL or board.get((x,y))==b or
                (x+y==-1 and b!=("1" if length==0 else "0"))):
                continue
            old=board|{(x,y):b}
            head=(h+(-1 if b=="0" else 1))%4
            if test is None or test(x,y,head,old):
                if rec(x,y,head,b+code[:6],old,length+1,b+bits):
                    if collect is None:
                        return True
                    found=True
        return found
    return rec(0,0,0,word[:7],first,0)


def common_sites(left,all_heads,test):
    """Intersection of sites visited on [-25,62) over all allowed histories."""
    common=None
    count=0
    for s in left:
        histories=[]
        check(past(s,all_heads[s],25,test,histories))
        count+=len(histories)
        for u in histories:
            sites=set(all_heads[s])
            x=y=h=0
            for b in reversed(u):
                dx,dy=STEP[h]
                x,y=x-dx,y-dy
                sites.add((x,y))
                h=(h+(-1 if b=="0" else 1))%4
            common=sites if common is None else common&sites
    check(count==4375 and len(common)==19)
    print("Common sites over",count,"pairs",sorted(common))
    triple={(1,0),(1,-1),(0,1)}
    shifts=[(2,0),(1,1),(4,0),(3,-1),(2,2),(3,1)]
    required=[sum((u-x,v-y) in common for u,v in triple) for x,y in shifts]
    check(required==[3,3,2,2,3,2])
    print("Required returns",list(zip(shifts,required)))


def main():
    forced=[s for s,board in futures(20) if past(s,board,17)]
    check(forced==["00001000011110100001","00001111010000100001"])
    c=profile(forced[0])
    check((c[0],c[9])==(1,5))
    print("Forced",forced,"costs at 0 and 9",c[0],c[9])
    c=profile(W*6)[:104]
    check((min(c),max(c))==(11,22))
    insertion=W*7+W[:14]+W*5
    check(all(insertion[i:i+8] in LEGAL for i in range(len(insertion)-7)))
    check(max(profile(insertion))==33)
    print("Standard active range 11 to 22. Delayed insertion reaches 33.")
    test=projection()
    all_heads=dict(futures(62))
    locked=set(all_heads)&STANDARD
    check(len(all_heads)==7242 and len(locked)==1)
    check(locked=={(W*2)[55:117]})
    left=[s for s,v in all_heads.items() if s not in locked and past(s,v,25,test)]
    check(len(left)==316)
    print("Candidates",len(left),"by cost",sorted(Counter(profile(s)[0] for s in left).items()))
    data="".join(s+"\n" for s in sorted(left)).encode("ascii")
    digest=sha256(data).hexdigest()
    check(digest=="636bd0debf9f9fe42e84faabfac7b6ccb7338daf60fd35340333303e8fe81653")
    print("SHA-256 of sorted LF-terminated words",digest)
    common_sites(left,all_heads,test)
    if len(sys.argv)>1:
        Path(sys.argv[1]).write_bytes(data)
    if len(sys.argv)>2:
        rows=[]
        for index,s in enumerate(sorted(left)):
            histories=[]
            past(s,all_heads[s],45,test,histories)
            rows.extend(f"{index} {u}\n" for u in sorted(histories))
        data="".join(rows).encode("ascii")
        digest=sha256(data).hexdigest()
        check(len(rows)==78334 and digest=="60191504ca1c4e8af20695ff364e0d1f777cc6a2a7815ce409d4cb49b83df2f3")
        print(len(rows),"backward words",digest)
        Path(sys.argv[2]).write_bytes(data)


if __name__=="__main__":
    main()

