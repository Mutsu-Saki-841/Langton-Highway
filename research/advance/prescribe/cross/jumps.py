"""Extremes of the one-window change of the least E inside this fixed bank."""
from bisect import bisect_right

from inverse import cached, solve
from ledger import require


def certify():
    # E_i, offset A_i, plane B_i, largest extra match.
    item=[(x.E,x.E-x.length-1,26*x.E-55*(x.length+1),y[-1]) for x,y in cached()]
    below,above=0,0
    cases=0
    # This covers all short lengths 200..3146 and the unlimited high-H
    # region for long lengths, represented by the correction-free row 3147.
    prev=None
    for r in range(200,3149):
        best=[None]*116
        for _,A,B,M in item:
            C=max(0,M-r+1)
            g=(A-C)%116
            if best[g] is None or best[g]<B-55*C:
                best[g]=B-55*C
        require(None not in best)
        if prev is not None:
            for g in range(116):
                diff=prev[g]-55-best[(g-1)%116]
                require(diff%29==0)
                below=min(below,diff//29)
                above=max(above,diff//29)
                cases+=1
        prev=best
    # When r >= 3147, all corrections vanish. Hold n mod 220 fixed.
    # H <= cap gives two consecutive saturations. H > maxB+55 is already
    # included above. The remaining H form a finite progression modulo 55.
    maxB=max(b for _,_,b,_ in item)
    levels=[sorted(b for _,a,b,_ in item if a%116==g) for g in range(116)]

    def cost(H,g,cap):
        if H<=cap:
            return 0
        i=bisect_right(levels[g],H)
        require(i>0)
        v=H-levels[g][i-1]
        require(v%29==0)
        return v//29

    for j in range(220):
        n=50000+((j-50000)%220)
        cap=max(b for e,_,b,_ in item if e%220==j)
        for H in range(cap+55,maxB+56,55):
            r,rem=divmod(26*n-H,55)
            require(r>=3147 and rem==0)
            g=(n-r)%116
            diff=cost(H-55,(g-1)%116,cap)-cost(H,g,cap)
            below=min(below,diff)
            above=max(above,diff)
            cases+=1
    require((below,above)==(-18577,17662))
    print('Fixed-bank minimum-E jumps:',below,above,'finite residue cases:',cases)
    for n,r,a,b in ((50046,8063,68623,50046),(50219,9007,50293,67955)):
        require(solve(r,n)[0]==a and solve(r+1,n)[0]==b)
        for k in (1,10**12):
            require(solve(r+104*k,n+220*k)[0]==a+220*k)
            require(solve(r+1+104*k,n+220*k)[0]==b+220*k)
        print(f'  n={n}, r={r}->{r+1}: {a}->{b}')


if __name__=='__main__':
    certify()
