"""One translated extra black cell per disturbance. Finite local test plus
a nonuniform-spacing regression. See the proof for arbitrary lengths.
"""
from near import BASE
from pristine import W,add,check,clean_tail
from geometry import old_rays,prior
from verify import history

Z=(-1,-4)
PH=W[64:]+W[:64]


def metrics(w,p):
    bad={}
    for r in (8,9,21):
        good={(W+W)[j:j+r] for j in range(104)}
        bad[r]=[i for i in range(len(w)-r+1) if w[i:i+r] not in good]
    active=set()
    counts={}
    for j in range(len(w)-1,-1,-1):
        if w[j]=="1":active.add(p[j])
        else:active.discard(p[j])
        counts[j]=len(active)
    return bad,counts


def inspect(gaps):
    pos=(0,0)
    start=0
    seed=set(BASE)
    centers=[]
    for k in gaps:
        check(k>=16)
        start+=104*k
        pos=add(pos,(2,-2),k)
        centers.append((start,pos))
        seed.add(add(pos,Z))
        start+=332
        pos=add(pos,(6,-6))
    check(len(seed)==22+len(gaps))
    w,prev,p,h=history(seed,start+320)
    bad,c=metrics(w,p)
    board=seed.copy()
    cursor=0
    for i,(t,z) in enumerate(centers):
        check((p[t],h[t])==(z,0))
        check(p[t+157]==add(z,Z) and prev[t+157]<0)
        check(w[t:t+157]==(PH*2)[:157] and w[t+157]!=PH[53])
        check(p[t+268]==add(z,(0,-4)) and h[t+268]==2)
        check(p[t+332]==add(z,(6,-6)) and h[t+332]==0)
        check(c[t+104]==23+len(gaps)-i)
        if len(gaps)==1:
            coords=[(x-z[0])-(y-z[1]) for x,y in p[t:t+333]]
            check(min(coords)==-7 and max(coords)==14)
            check(w[t+194:t+268]==W[-74:])
            print("single: phase-0 site",add(p[t+268],z,-1),"phase-64 site",add(p[t+332],z,-1))
            print("local x-y range",min(coords),max(coords))
        for j in range(cursor,t+268):
            board.symmetric_difference_update((p[j],))
        cursor=t+268
    check(clean_tail(board,p[cursor],h[cursor]))
    peak=max(c.values())
    check(peak==23+len(gaps))
    for r,n in ((8,11),(9,15),(21,44)):
        check(len(bad[r])==n*len(gaps))
        check(bad[r][-1]==centers[-1][0]+193)
        if len(gaps)==1:
            check(all(centers[0][0]+157-r+1<=j<=centers[0][0]+193 for j in bad[r]))
            print("bad",r,n,bad[r][0]-centers[0][0],bad[r][-1]-centers[0][0])
    if len(gaps)==1:
        check([j-centers[0][0] for j,v in c.items() if v==24]==[104])
    print("sample: disturbances",len(gaps),"peak",peak,"last entry",centers[-1][0]+194)


def main():
    check(not prior(Z,old_rays()))
    inspect([16])
    inspect([16,37,21,49,40,16,25,52,29])
    print("Pulse checks passed.")


if __name__=="__main__":
    main()
