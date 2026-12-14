from locality import *
F={k:factors(W,k)for k in range(5,15)}
t='011010000100'
def best(P,tmin=1,L=250):
 live={P};seen={}
 for n in range(len(P),L):
    for w in sorted(live):
        if w.count(t)<tmin: continue
        for b in '01':
            u=w+b
            if u[-11:]in F[11] or not replay(u):continue
            # consider u+W rotation
            for p in range(104):
                z=W[p:]+W[:p]
                s=u+z
                if not replay(s[:len(u)+40]):continue
                v=tuple(sum(s[i:i+k]not in F[k] for i in range(len(u)))for k in (10,11,12))
                if min(v[:2])<=3 and v[-1]>2*min(v[:2]):
                    if v not in seen and replay(u+z*8):
                        print(n,v,p,u,flush=True)
                        seen[v]=(p,u)
    live={w+b for w in live for b in "01" if (w+b)[-11:]in F[11]and replay(w+b)}
    if not live:break
 return seen
if __name__=="__main__":best(t,2,160)
