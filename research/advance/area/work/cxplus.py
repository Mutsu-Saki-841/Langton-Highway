from cxlearn import *
def extend():
 z,pat=get("d10")
 # Base left contexts before arcs
 for x in (M+D,M+A+A,M+B+A,M+C+A):
    for cen,nmax in [('AA',3),('ABA',1)]:
        key=x+':'+expand(cen)
        for q in range(nmax+1):
            for y in (D,A+B,A+A,A+B+B,A+B+A,A+B+C):
                if any(x0==key and b==q and y.startswith(v)for x0,p,b,v in pat):continue
                if accept(key,y,-1,q):pat.add((key,-1,q,y))
 for x,p in ((M+D,-2),(M+C+A,-1)):
    for y in (D+B+B[:4],D+B+C+B[:4],A+B+A,A+B+B,A+B+C):
        if accept(x,y,p,4):pat.add((x,p,4,y))
 return z,pat
if __name__=='__main__':
 z,pat=extend()
 print('count',len(z),len(pat),flush=True)
 save('plus10',z,pat)
 rawtest(z,pat)
