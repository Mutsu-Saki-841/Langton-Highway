"""Low-cost connection records for an active cap of 29.

Run python -B connections29.py ./priced ./scattering. The second binary
independently replays every input from a twice-longer incoming arm.
"""
from collections import Counter
import sys
from connections28 import singles,expand,run,MP
from twoimport import inwards
from verify import DF,history
from pristine import check


def support(items,rows,cap):
    seeds={k:b for k,b in items}
    spectrum=Counter()
    horizon=0
    r=0
    dmin=0
    dmax=0
    first=set()
    for ks,end,x,y in rows:
        seed=MP|seeds[ks]
        stop=max(1+max(ks),end)
        w,prev,p,h=history(seed,stop)
        check(h[end]==0 and p[end]==(x,y))
        r=max(r,max(abs(k) for q in p for k in DF(q)))
        dmax=max(dmax,max(map(sum,p)),x+y+3)
        dmin=min(dmin,min(map(sum,p)),x+y-7)
        first.add(sum(p[ks[0]]))
        horizon=max(horizon,stop)
        spectrum[x+y]+=1
    print("cap",cap,"fold offsets",sorted(spectrum.items()),"max time",horizon,
          "max radius",r,"range",dmin,dmax,"first levels",sorted(first))
    check(horizon<=1000 and r<=30)
    if cap==25:
        check(spectrum==Counter({12:8}) and first=={-1,1,3})
        check((dmin,dmax)==(-7,19))
    else:
        check(spectrum==Counter({12:47,14:13,16:10,18:6}))


def main(exe,alternate=None):
    a=singles()
    h,r=run(exe,a,28,alternate)
    check(h==Counter({2:2}))
    from near import play
    for ks,z in a:
        status,t,_,data=play(set(MP|z),28,4096,True)
        if status=="terminal":
            check(t<=280 and data[:2]==((0,-4),2))
    b=expand(a,27,4096)
    h,r=run(exe,b,28,alternate)
    check(len(b)==2762 and h==Counter({1:17,2:163}))
    c=expand(a,23,4096)
    d=expand(c,24,4096)
    h,r=run(exe,d,25)
    support(d,r,25)
    c=expand(a,24,4096)
    d=expand(c,25,8192)
    check(len(d)==127919)
    h,r=run(exe,d,26,alternate)
    check(h==Counter({0:76,1:1605,2:5386,3:12}))
    support(d,r,26)
    print("All 29-active record checks passed.")


if __name__=="__main__":
    main(*sys.argv[1:])
