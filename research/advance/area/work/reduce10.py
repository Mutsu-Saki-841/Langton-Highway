from endtri import *
from functools import lru_cache
import re
@lru_cache(None)
def regex(x,p,q,z):
    if ':'in x:x,mid=x.split(':')
    else:mid=D
    def arm(s,b):
        if b==-1:return f'(?:{s}|{B})*'
        n=b if b>=0 else -b-1
        cont=',' if b<0 else''
        return f'(?:{s})*(?:{B}(?:{s})*){{{n}{cont}}}'
    if z.startswith('^'):z=D+B+'(?:'+C+'|'+T22+')*'+z[1:]
    return re.compile(x+arm(C,p)+mid+arm(C+'|'+T22,q)+z)
def prune(z,pat):
    z={w for w in z if not any(v in w for v in z-{w})and not any(regex(*rule).search(w)for rule in pat)}
    ret=set()
    for x,p,q,r in sorted(pat,key=lambda a:(len(a[0])+len(a[3]),a)):
        if not any(x.endswith(y)and (p==s or s==-1) and q==d and r.startswith(t)for y,s,d,t in ret):
            ret.add((x,p,q,r))
    return z,ret
def minit(name,base,seed,steps=140):
    zz,pp=base;z,pat=seed
    for k in range(steps):
        G=reggraph(z,pat)
        bad,sol=proof(G,10,16,5,70)
        print(k,len(z),len(pat),len(G[0]),len(bad),len(sol),flush=True)
        if not bad or sol:break
        samples=[w+(W*6)[i:]for w,i,v in bad]
        matches={};opts=[]
        for item in pp-pat:
            reg=regex(*item)
            covered={i for i,s in enumerate(samples)if reg.search(s)}
            if covered:
                opts.append(item);matches[item]=covered
        for w in zz-z:
            covered={i for i,s in enumerate(samples)if w in s}
            if covered:
                opts.append(w);matches[w]=covered
        need=set(range(len(samples)))
        while need:
            def score(item):
                weight=120+len(item) if isinstance(item,str) else (190+len(item[-1])+(1500 if item[-1].startswith('^')else 0))
                return (len(need&matches[item])/weight,str(item))
            win=max(opts,key=score)
            if not need&matches[win]:
                print('missing',samples[min(need)][:700]);raise ValueError
            if isinstance(win,str):z.add(win)
            else:pat.add(win)
            need-=matches[win]
        save(name,z,pat)
    return z,pat
if __name__=='__main__':
 full=prune(*get('ender-valid'));save('cut10',*full)
 print('trim',len(full[0]),len(full[1]),flush=True)
 z,pat=get('min11')
 z&=full[0];pat&=full[1]
 for w in full[0]:
    if len(w)<=75:z.add(w)
 for u in full[1]:
    x,p,q,r=u
    if not r.startswith('^')and p==-1 and x in (M+D,M+C+A,M+B+A,M+A+A)and q<=3:pat.add(u)
 minit('g10',full,(z,pat))
