"""Small phase checks for the 21-site locality radius. No search tree."""
from collections import defaultdict
from replay import W, GOOD, PHASES, check, step


def main():
    pos=[]
    x=y=h=0
    for c in W:
        pos.append((x+y,y-x))
        x,y,h=step(x,y,h,int(c))
    check((x,y,h)==(-2,2,0),"cycle")
    check(len({(W+W)[j:j+20] for j in range(104)})==104,"phase uniqueness")
    check({d for d,f in pos}==set(range(-7,4)) and min(f for d,f in pos)==0
          and max(f for d,f in pos)==10,"strip")

    def at(t):
        n,j=divmod(t,104)
        d,f=pos[j]
        return d,f+4*n

    # Classes modulo drift. Expose all occurrences of a representative
    # chosen to have the given d and y=0 or 1.
    by_class=defaultdict(list)
    for j,(d,f) in enumerate(pos):
        y0=(d+f)//2
        by_class[d,y0%2].append((j-104*(y0//2),int(W[j])))
    check(len(by_class)==22,"class count")
    for (d,p),visits in by_class.items():
        bits=[b for t,b in sorted(visits)]
        check(bits==[i%2 for i in range(len(bits))],"alternation")
        if d in (-7,3):
            check(bits[-1]==0,"final black edge")
    fresh={j for j in range(104) if all(at(t)!=at(j) for t in range(-312,j))}
    allowed=[j for j in sorted(fresh) if W[j]=='0' and (W[-7:]+W[:j])[-7:]+'1' in GOOD]
    check(all(W[j]=='0' for j in fresh) and allowed==PHASES,"first changes")
    strict=[j for j in range(104) if at(j)[1]>max(at(t)[1] for t in range(-104,j))]
    check(strict==[45,46,55,56] and not set(strict)&set(allowed),"strict records")
    print('phase  d  f   nearest prior distances to rows -7,...,3  max')
    previous=[at(t) for t in range(-312,104)]
    for j in sorted(fresh):
        d,f=at(j)
        # All rows have a point read before j within distance <= 9.
        closest=[min(max(abs(a-d),abs(b-f)) for a,b in previous[:312+j] if a==r)
                 for r in range(-7,4)]
        check(max(closest)<=10,"old parallel edge")
        check(all(any(b==r for a,b in previous[:312+j]) for r in range(f-10,f+int(j not in strict))),
              "near edge precedes the first discrepancy")
        print(j,d,f,closest,max(closest))
    print("Strict records: phase, forced bad window, two-letter suffixes with legal third window")
    for j in strict:
        head=W[j-7:j]+'1'
        ok=[]
        for tail in ('00','01','10','11'):
            s=head+tail
            check(s[:8] not in GOOD and s[1:9] not in GOOD,'first two')
            if s[2:10] in GOOD:
                ok.append(tail)
        check(ok==(['10'] if j in (46,56) else []),'third window')
        if ok:
            x=y=h=0
            for ch in W[:j]:
                x,y,h=step(x,y,h,int(ch))
            u,v,k=step(*step(x,y,h,1),1)
            check(h==0 and v-u==y-x and u+v==x+y-2,'second edge site')
        print(j,head,ok)
    print('All 22 classes, 104 phases, 22 fresh phases and four strict records checked.')


if __name__=="__main__":
    main()
