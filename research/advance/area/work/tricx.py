from trimore import *
def extras(z,pat):
 for l in (M+D,M+C+A,A[-10:]+B+A,M+A+A,M+B+A):
    for ctr,maxq in ((D,4),(A+A,4),(A+B+A,2)):
        x=l if ctr==D else l+':'+ctr
        for q in (maxq-1,maxq):
            for y in (D,A+B,A+A+B,A+B+A,A+B+B,A+B+C):
                if any(u==x and p==-1 and v==q and y.startswith(s)for u,p,v,s in pat):continue
                if accept(x,y,-1,q):pat.add((x,-1,q,y))
 for x,p in ((M+D,-2),(M+C+A,-1)):
    pat.add((x,p,4,'^1100001101000010'+B))
 return z,pat
if __name__=='__main__':
 z,pat=extras(*get('BAdry'))
 save('triplus',z,pat)
 rawtest(z,pat)
