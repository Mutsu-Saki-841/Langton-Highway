from pairlearn import *
import re
@lru_cache(None)
def rule(x,p,q,z):
 def arm(s,b):
    m=b<0
    n=-b-1 if m else b
    if m:return f'(?:{s}|{B})*' if not n else f'(?:{s})*(?:{B}(?:{s})*){{{n},}}'
    return f'(?:{s})*(?:{B}(?:{s})*){{{n}}}'
 return re.compile(x+arm(C,p)+D+arm(C+"|"+T22,q)+z)
def minloop(name,full,k=11,p=9,q=5,steps=100,seed=None):
 lit,reg=full
 z,pat=(set(),set())if seed is None else seed
 for t in range(steps):
    G=reggraph(z,pat)
    missing,real=proof(G,k,p,q,300)
    if real:print("actual",real[:1]);break
    print(t,len(z),len(pat),len(G[0]),len(missing),flush=True)
    if not missing:break
    ls=Counter();rs=Counter()
    for w,i,v in missing:
        s=w+(W*6)[i:]
        miss={word for word in lit-z if word in s}
        extra={r for r in reg-pat if rule(*r).search(s)}
        if not miss and not extra:
            print('new failure',w,i,v[:1]);raise ValueError
        ls.update(miss);rs.update(extra)
    choice=[(2.2*u/(50+len(a)),0,a)for a,u in ls.items()]
    choice+=[(u/(60+len(r[-1])),1,r)for r,u in rs.items()]
    value,bit,win=max(choice)
    if bit:pat.add(win)
    else:z.add(win)
    save(name,z,pat)
 return z,pat
if __name__=='__main__':
 minloop('min11',get('adT'),seed=(data(),set()))
