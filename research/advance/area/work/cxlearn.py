from c10fast import *
def dry(z,pat,steps=60,name="d10",maxlen=170):
 for t in range(steps):
    G=reggraph(z,pat)
    bad,sol=proof(G,10,16,5,100)
    if sol:print("actual",sol[:1]);break
    fs=Counter(a for w,i,v in bad for a in v[:2]if len(a)<=maxlen)
    add=set()
    for w,h,v in bad:
        if any(s in w+(W*5)[h:]for s in add):continue
        a=[x for x in v[:4]if x in fs]
        if a:add.add(max(a,key=lambda k:(fs[k]/len(k),k)))
    print(t,len(z),len(pat),len(G[0]),len(bad),len(add),flush=True)
    if not add or t%10==9:
        for w,h,v in bad[:3]:print(h,parse(w),len(v[0]),parse(v[0]))
    if not add:break
    z.update(add)
    save(name,z,pat)
 return z,pat
if __name__=='__main__':
 z,pat=get('cx10')
 dry(z,pat)
