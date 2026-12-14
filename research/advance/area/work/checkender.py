from endtri import *
from contextlib import redirect_stdout
from io import StringIO
def test(z,pat,name='ender-valid'):
 ok=set();err=[]
 for idx,(x,p,q,r)in enumerate(sorted(pat)):
    try:
        if r.startswith('^'):
            with redirect_stdout(StringIO()) as f:run3(x=x,p=p,q=q,z=r[1:])
        elif not accept(x,r,p,q):raise ValueError('oracle')
        ok.add((x,p,q,r))
    except Exception as e:
        err.append((x,p,q,r))
        print('bad',idx,parse(x),p,q,parse(r),str(e)[:100],flush=True)
    if idx%25==0:print('verified',idx,len(ok),len(err),flush=True)
 print('final',len(ok),len(err),flush=True)
 save(name,z,ok)
 evaluate(z,ok)
if __name__=='__main__':test(*get('ender'))
