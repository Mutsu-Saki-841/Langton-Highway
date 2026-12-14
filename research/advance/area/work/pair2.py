from pairedceg import *
def basic2():
 pat=basic()
 for z in ('AA','AB','AAB','AABB','AABC','AABA','ABA','ABB','ABC'):
    if not replay(expand(z)):continue
    for q in (3,2,1,0):
        if any(expand(z).startswith(w)and p==q for x,a,p,w in pat):continue
        if oracle(M+D,expand(z),-1,q):pat.add((M+D,-1,q,expand(z)))
 return pat
if __name__=='__main__':
 z,_=get('reg1');pat=basic2()
 print(len(pat))
 rawtest(z,pat)
