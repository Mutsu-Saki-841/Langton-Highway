"""Independent finite table for the possible contact of E' with A.

The q<=21 signed shifts are an overestimate, as are the straight-B options
after ignoring which first phase produces each of the shifts. See higher.md.
"""
from itertools import product
from replay import check


straight={11:{-2},13:{-2,-4,6},14:{-4,6,8},15:{-6,6,8,10},
          16:{-6,0,2,4,6,8,10,12},17:{-8,-6,-4,0,2,4,6,8,10,12,14}}
turns=sorted((b,u) for b,options in straight.items() for u in options)
reversals=[(q,-d) for q in range(15,22) for d in range(12,2*(q-9)+1,2)]+[(21,14)]

print("allowance, qA, sA, qB, straight shift, qD, sD, J3-J0, J3-J1")
count=0
for (a,s),(b,u),(d,t) in product(reversals,turns,reversals):
    allowance=47-a-b-d
    h=s+u-t
    if allowance<0 or min(abs(h),abs(h-s))<12:
        continue
    print(allowance,a,s,b,u,d,t,h,h-s)
    count+=1
    check(a in (15,16) and s==-12,"short A")
    check(allowance==0 or (allowance==1 and a==15 and h==12 and h-s==24),"residue")
check(count==22,"number of combinations")
