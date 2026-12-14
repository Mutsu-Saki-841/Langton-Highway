"""Classify N5=0 with at most three black cells by first-read branching."""
from three import W,replay,profile,check
from collections import Counter

ZERO=((-2,-4),(0,-6),(1,-5))

def prove():
    check({i for i in range(32)if f'{i:05b}'not in W+W}=={0,10,14,17,31})
    # The four other words have the same first and fifth bit and make
    # four steps around a unit square. A revisit requires opposite bits.
    w,p,d,k,drift,first=replay(ZERO,451)
    check((k,p[451],drift)==(103,-7j,2-2j))
    check([first[complex(*z)]for z in ZERO]==[228,240,246])
    check(profile(w)[0][5]==0)
    length=1024
    survivors=[]
    seen={}
    calls=Counter()
    steps=Counter()
    deepest=Counter()
    def visit(z,d,f,t,A):
        entered=t;m=len(A)
        calls[m]+=1
        stack=[]
        while t<length:
            if z not in seen and m<3:
                if t<4 or (2*f+1)&31!=10:
                    seen[z]=0
                    visit(z+d*1j,d*1j,(2*f+1)&15,t+1,A+(z,))
                    del seen[z]
            bit=seen.get(z,0)
            v=2*f+bit
            t+=1
            if t>=5 and v==10:break
            stack.append((z,seen.get(z)))
            f=v&15
            seen[z]=1-bit
            d*=1j if bit else -1j
            z+=d
        else:
            survivors.append(tuple((int(a.real),int(a.imag))for a in A))
        steps[m]+=t-entered
        deepest[m]=max(deepest[m],t)
        for z,old in reversed(stack):
            if old is None:del seen[z]
            else:seen[z]=old
    visit(0j,1j,0,0,())
    check(not seen and survivors==[ZERO])
    print("first-read calls",sorted(calls.items()))
    print("default steps",sorted(steps.items()))
    print("maximum read length",sorted(deepest.items()))
    print("unique survivor at length",length,*survivors)
    print("E 451, phase",k,"N5..N10",*[profile(w)[0][j]for j in range(5,11)])
    print("PASS")
if __name__=='__main__':prove()
