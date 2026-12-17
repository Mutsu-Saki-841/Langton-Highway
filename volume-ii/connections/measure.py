"""Compute the activity at all 104 phases of the standard word."""
from collections import Counter
from replay import W,step,check


def phase(start):
    x=y=h=0
    colours={}
    waits={}
    for r in range(5):
        for j,c in enumerate((W+W)[start:start+104]):
            b=int(c)
            z=x,y
            if z in colours:
                check(colours[z]==b,'alternation')
            elif b:
                waits[z]=r*104+j+1
            colours[z]=1-b
            x,y,h=step(x,y,h,b)
        if not r:
            dx,dy=x,y
            check(abs(dx)==abs(dy)==2,'drift')
        check(h==0 and x==dx*(r+1) and y==dy*(r+1),'translation')
    check(max(waits.values())<=116,'last paid site')
    return len(waits),max(waits.values())


if __name__=='__main__':
    costs,times=zip(*(phase(i) for i in range(104)))
    print('Phase costs',*costs)
    print('Histogram',sorted(Counter(costs).items()))
    print('Sum, minimum, maximum, cost at phase 64, last first black',
          sum(costs),min(costs),max(costs),costs[64],max(times))
    check(sum(costs)==1676 and costs[64]==22 and min(costs)==11,'phase data')
