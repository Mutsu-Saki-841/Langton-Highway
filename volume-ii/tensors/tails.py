"""Finite checks for the eventual *exact* ranks of the checkerboard test."""
from check import W, factors, failures, trace, need
from itertools import combinations

def high_words():
    good=factors(14)
    wds={w for w in good if not failures(w)}
    for _ in range(14,126):
        wds={w+c for w in wds for c in '01'
             if w[-13:]+c in good and not failures(w+c)}
    return wds

def whites(w):
    return {z for z,v in trace(w)[1].items() if v[0][1]=='0'}

def endings():
    std=factors(126)
    extra=set()
    for h in (1,2,3):
        j=(61+h-126)%104
        common=(3*W)[j:j+126-h]
        w=common+'110'[:h]
        need(not failures(w) and all(w[i:i+20] in factors(20) for i in range(107)))
        extra.add(w)
    need(high_words()==std|extra and len(std)==104 and len(extra)==3)
    need(len(factors(20))==104 and W[61:64]=='000' and not extra & std)
    print('Length 126: 104 phases + 3 tails ending in 1,11,110. All pass k=20.')
    u=W[:61]
    need(trace(u)[0]==(-7,2,3))
    for suffix in ['000','110']:
        v=trace(u+suffix)[1]
        points=[z for z,d in v.items() if d[0][0]>=61]
        need(set(t for z in points for t,c in v[z])==({61,62,63} if suffix=='110' else {61,62}))
        need(min(y-x for x,y in points)>=7)
        need(not failures(u+suffix))
        print(suffix,'fresh points',points)
    need(min(y-x for x,y in trace(W)[1])==0)
    need(max(y-x for x,y in trace(W)[1])==10 and trace(W)[0]==(-2,2,0))

def distinguish():
    phases=[]
    for j in range(104):
        w=(8*W)[j:j+624]
        early={z for z in whites(w[:123]) if abs(z[0])+abs(z[1])<=8}
        late=whites(w)
        for t in range(123,len(w)):
            if (j+t)%104==61:
                late.update(whites(w[:t]+'110'))
        phases.append((early,late))
    for r in [0,1]:
        sets=[({z for z in a if sum(z)%2==r},b) for a,b in phases]
        need(all(a-d or c-b for (a,b),(c,d) in combinations(sets,2)))
        print('parity',r,'all',104*103//2,'phase pairs separated in radius 8')

if __name__=='__main__':
    endings()
    distinguish()
    print('OK')
