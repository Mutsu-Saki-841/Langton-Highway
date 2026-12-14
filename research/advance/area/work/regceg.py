from regshort import *
import json
def run(name,z,pat,steps=50,lim=350):
 for i in range(steps):
    G=reggraph(z,pat)
    missing=[];real=[]
    for k,p,q in [(10,16,5),(11,9,5)]:
        bad,sol=proof(G,k,p,q,80); missing.extend(bad);real.extend(sol)
    if real:
        print('EX',real[:2]);break
    learn={v[0]for w,h,v in missing}
    if learn&z:raise ValueError('rejected',learn&z)
    print(i,len(z),max(map(len,z)),len(pat),len(G[0]),len(missing),len(learn),flush=True)
    if (i%5==4 or i==steps-1 or len(z)>lim) and missing:
        for w,h,v in missing[:4]:print(len(w),h,parse(w),parse(v[0]))
    if not learn or len(z)>lim:break
    z.update(learn)
    (P/f'{name}.json').write_text(json.dumps([sorted(z),sorted(pat)]))
 return z,pat
def get(name):
 z,pat=json.loads((P/f'{name}.json').read_text())
 return set(z),set(map(tuple,pat))
if __name__=='__main__':run('reg1',data(),initial(),30)
