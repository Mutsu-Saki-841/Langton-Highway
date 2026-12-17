"""Cartesian record check and an explicit example for a relaxed model.

The relaxation resets position, heading, and word context between returns.
Its example makes no claim to be a single physical ant trajectory.
"""
from itertools import product
from collections import Counter
from replay import check,step,W,GOOD,STEPS

def check_record():
    # Seven readings on each side of the first arrival at x=0. Check
    # first visits to x=0 are white and all repeated visits alternate.
    output=Counter()
    for v in product('01',repeat=14):
        s=''.join(v)
        if any(s[i:i+8] not in GOOD for i in range(7)):
            continue
        x=y=0
        h=1
        for b in reversed(s[:7]):
            dx,dy=STEPS[h]
            x,y=x-dx,y-dy
            h=(h+2*int(b)-1)%4
        seen={}
        for i,a in enumerate(s):
            if i<7 and x>=0:
                break
            b=int(a)
            if i==7:
                check((x,y,h)==(0,0,1),"backward reconstruction")
            if seen.get((x,y),0 if x==0 else b)!=b:
                break
            seen[x,y]=1-b
            x,y,h=step(x,y,h,b)
        else:
            output[s[5:11], max(i for i,j in seen)]+=1
    print("Crossing block, maximal x within 14 reads, count")
    print(sorted(output.items()))
    check(output==Counter({('100001',0):20,('010000',1):6}),"record patterns")


def reset_example():
    # Legal excursions for a wall with arbitrary resets. No reset changes a
    # site of the wall. Each begins on x=0 heading east and stops at x=-1.
    choices=[2,6,8,6,8,6,8,6,4,4,4,4,2,8,6,6,2]
    old={}
    print("entry y, exit y, maximum x, bits")
    heights=[]
    for a in choices:
        x,y,h=0,a,1
        w=''
        top=0
        while x>=0:
            top=max(top,x)
            bit=old.get((x,y),0)
            old[x,y]=1-bit
            w+=str(bit)
            check(len(w)<1000,'exit')
            x,y,h=step(x,y,h,bit)
        check(all(w[i:i+8] in GOOD for i in range(len(w)-7)),w)
        check(len(w)>=8 or w in W+W,w)
        print(a,y,top,w)
        heights.append(top)
    check(max(heights)==7,"depth")


if __name__=='__main__':
    check_record()
    reset_example()
