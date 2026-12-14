from pairsingle import *
from functools import lru_cache
@lru_cache(None)
def accept(x,z,p,q):
 if not replay(x.split(':')[0])or not replay(z):return 0
 return oracle(x,z,p,q)
def possible(w,i,viol,heavy=False):
 s=w+(W*3)[i:]
 # Middle full D only
 js=[];j=0
 while True:
    j=s.find(D,j)
    if j<0:break
    js.append(j);j+=len(D)
 for j in reversed(js):
    l=s[:j];p=0
    while l.endswith((M+B,M+C)):
        if l.endswith(M+B):p+=1;l=l[:-len(B)]
        else:l=l[:-len(C)]
    R=s[j+len(D):]
    if l.endswith(M+D):x=M+D
    elif heavy and l.endswith(M+A):x=M+A
    else:continue
    if not R:continue
    q=0;right=[(0,R)]
    while R.startswith((B,C,T22)):
        if R.startswith(B):q+=1;R=R[len(B):]
        elif R.startswith(T22):R=R[len(T22):]
        else:R=R[len(C):]
        if q>7:break
        right.append((q,R))
    for h,(q,z)in enumerate(reversed(right)):
        if h>=2 and not heavy:break
        for a in ((-1,p)if heavy else(-1,)):
            if len(z)<10:continue
            for k in (42,74,116)if heavy else(42,76):
                y=z[:k]
                if not replay(y):break
                if accept(x,y,a,q):
                    lo=0;hi=len(y)
                    while hi>lo+1:
                        mid=(lo+hi)//2
                        if accept(x,y[:mid],a,q):hi=mid
                        else:lo=mid
                    return x,a,q,y[:hi]
    # fallback
 return None
def save(name,z,pat):
 (P/f'{name}.json').write_text(json.dumps([sorted(z),sorted(pat)]))
def adapt(name,z,pat,k=11,p=9,q=5,steps=60,lim=700,budget=30,heavy=False):
 for i in range(steps):
    G=reggraph(z,pat)
    missing,real=proof(G,k,p,q,budget)
    if real:print('EX',real[:2]);break
    learn=set();fresh=set()
    for w,h,v in missing:
        if any(ss in w+(W*3)[h:]for ss in learn):continue
        t=possible(w,h,v,heavy)
        if t:fresh.add(t)
        else:learn.add(v[0])
    if fresh&pat:raise ValueError('reg filter',fresh&pat)
    if learn&z:raise ValueError('literal filter',learn&z)
    print(i,len(z),max(map(len,z)),len(pat),len(G[0]),len(missing),len(learn),len(fresh),flush=True)
    if (i%5==4 or i==steps-1 or len(z)>lim) and missing:
        for w,h,v in missing[:2]:print(len(w),h,parse(w),parse(v[0]))
    if not (learn or fresh) or len(z)>lim:break
    z.update(learn);pat.update(fresh)
    save(name,z,pat)
 return z,pat
if __name__=='__main__':adapt('ad11',data(),basic2(),steps=80,heavy=False)
