from pair2 import *
def single(name,z,pat,k=11,p=9,q=5,steps=60,lim=600):
 for i in range(steps):
    G=reggraph(z,pat)
    missing,real=proof(G,k,p,q,75)
    if real:
        print('EX',real[:2]);break
    learn={v[0]for w,h,v in missing}
    if learn&z:raise ValueError('rejected',learn&z)
    print(i,len(z),max(map(len,z)),len(pat),len(G[0]),len(missing),len(learn),flush=True)
    if (i%5==4 or i==steps-1 or len(z)>lim) and missing:
        for w,h,v in missing[:2]:print(len(w),h,parse(w),parse(v[0]))
    if not learn or len(z)>lim:break
    z.update(learn)
    (P/f'{name}.json').write_text(json.dumps([sorted(z),sorted(pat)]))
 return z,pat
if __name__=='__main__':single('pair11',data(),basic2(),steps=65)
