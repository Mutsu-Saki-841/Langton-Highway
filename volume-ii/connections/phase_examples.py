"""Short witnesses for the seven first-departure phase lower bounds.

The words were extracted from the successful leaves and are stored here
explicitly. Nothing from the large tables is read at execution time.
"""
from replay import W,step,check,GOOD

BODY={
    14:"",
    32:"111010000111101000010010000",
    60:"111010000101100001101100001100001",
    61:"11110000",
    62:"10000",
    75:"11101000010010000100100001011110000100100001111010000100001111010000101100111100110000110010110110",
}

for phase,prefix in BODY.items():
    word=40*W+W[:phase]+prefix+12*W
    first=40*104+phase
    z=first+len(prefix)
    x,y,h=80,-80,0
    state={}
    points=[]
    sites=[]
    for i,b in enumerate(word):
        if i>=7:
            check(word[i-7:i+1] in GOOD,"eight")
        if i==first:
            check(b=="1" and W[phase]=="0" and (x,y) not in state,"deviation")
            origin=x,y
        if i==z+728:
            a,c=[(-1,1),(1,1),(1,-1),(-1,-1)][h]
            check(h in (0,3),"outgoing orientation")
            clearance=a*x+c*y-max(a*i+c*j for i,j in points[:z])
            check(clearance>20,"past")
        check(state.get((x,y),int(b))==int(b),"colour")
        if i>=first and b=="1" and (x,y) not in state:
            sites.append((i-first,x,y))
        state[x,y]=1-int(b)
        points.append((x,y))
        x,y,h=step(x,y,h,int(b))
    check(min(y-x for x,y in points[first:])>=-140,"no older incoming visit")
    check(len(sites)==(11 if phase==14 else 16 if phase==75 else 13),"cost")
    distance=max(abs(x-origin[0])+abs(y-origin[1]) for _,x,y in sites)
    print(phase,len(prefix),h,clearance,len(sites),sites[-1][0],distance)
