"""Check the geometry of all finite pilot cases needed at active cap 26.

Run python -B geometry.py ./scattering[.exe] after compiling scattering.c.
This is independent of the separate study of eventually eight-legal words.
"""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from twentyfive import short_and_long, R
from near import BASE, W, check
from pristine import clean_tail
from verify import DF, history, realise


def old_rays():
    # Phase 64 faces N. Each period adds (2,-2) in this frame.
    _,_,p,h = realise(W[64:]+W[:64])
    check(p[-1]==(2,-2) and h[-1]==0)
    reps = [(x-2,y+2) for x,y in p[:-1]]
    return reps


def prior(z,reps):
    # z = r - k*(2,-2) for a point r of the preceding period and k>=0.
    return any(x+y == sum(z) and x >= z[0] and (x-z[0])%2 == 0 for x,y in reps)


def classify(exe):
    check(max(abs(k) for p in realise(W)[2] for k in DF(p))==10)
    check(max(abs(k) for p in realise(W[64:]+W[:64])[2] for k in DF(p))==7)
    jobs = short_and_long()
    reps = old_rays()
    histogram = Counter()
    imports = Counter()
    guard = Counter()
    for base in range(0,len(jobs),4000):
        batch = jobs[base:base+4000]
        inp=[]
        for z,(_,_,_,b) in enumerate(batch):
            points=" ".join(f"{x} {y}" for x,y in sorted(b))
            inp.append(f"{z} {len(b)} {points}\n")
        result = subprocess.run([str(Path(exe).resolve()),"25","detail"],text=True,
                                input="".join(inp),stdout=subprocess.PIPE,check=True)
        out=result.stdout.splitlines()
        check(len(out)==len(batch))
        for cnt,line in enumerate(out):
            vals = list(map(int,line.split()))
            num,end = vals[:2]
            check(num==cnt and end!=0 and abs(end)<=8554)
            if end<0:
                continue
            _,_,x,y,h=vals
            j,b,c,seed=batch[num]
            k = len(seed)-len(BASE)
            fresh = sum(not prior(pt,reps) for pt in seed-BASE)
            histogram[k,h] += 1
            imports[k,fresh] += 1
            check(1<=k<=3 and fresh>=min(k,2), k,h,seed)
            check(k!=1 or h==2)
            check(k>2 or h in (1,2))
            # Recheck every claimed terminal seed in a separate Python walk.
            nt=max(end+116,j+1,b+1,c+1)
            w,prev,p,heads=history(seed,nt)
            check(p[end]==(x,y) and heads[end]==h and w[end:end+104]==W)
            board = seed.copy()
            for q in p[:end]:
                board.symmetric_difference_update([q])
            check(clean_tail(board,p[end],h) and end>j)
            check(w[:j]==(W[64:]+W*3)[:j] and w[j]!=W[(64+j)%104])
            first_blacks = [a for a in range(nt) if w[a]=='1' and prev[a]<0]
            check(first_blacks[22:]==[t for t in [j,b,c] if t>=0])
            check(first_blacks[-1]<R)
            if k<=2:
                # In DF coordinates e_out is -f at heading 2 and +d at heading 1.
                axis = 1 if h==2 else 0
                sign = -1 if h==2 else 1
                center = DF(p[j])
                along = [sign*(DF(q)[axis]-center[axis]) for q in p[:end+1]]
                across = [abs(DF(q)[1-axis]-center[1-axis]) for q in p[:end+1]]
                sigma = max(0,along[-1])
                dev = max(max(across),-min(along),max(along)-sigma)
                check(dev<=18,dev,k,h,j,b,c)
                guard[k,h]=max(guard[k,h],dev)
    print("terminal by (extra count, heading)",sorted(histogram.items()))
    print("terminal by (extra count, fresh imports)",sorted(imports.items()))
    print("max segment error by (extra count, heading)",sorted(guard.items()))
    check(sum(histogram.values())==1141)
    check(histogram==Counter({(1,2):1,(2,1):6,(2,2):82,
                           (3,0):17,(3,1):610,(3,2):414,(3,3):11}))
    check(imports==Counter({(1,1):1,(2,2):88,(3,2):8,(3,3):1044}))
    print("All finite classifications passed.")


if __name__=="__main__":
    classify(sys.argv[1])
