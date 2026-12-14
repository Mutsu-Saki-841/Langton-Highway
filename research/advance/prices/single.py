"""Eliminate or exhibit single-cell improvements at prices 225..239."""
import csv
from three import ROOT,check,replay,profile,long

def test():
    coeff=list(csv.DictReader((ROOT/'coefficients.csv').open(encoding='ascii')))
    target={int(x['r']):(int(x['slope']),int(x['intercept_X']))for x in coeff}
    result={}
    n=0;extra=[]
    for s in csv.DictReader((ROOT/'../pair-audit/parents.csv').open(encoding='ascii')):
        p,q,e,c=map(int,(s['x1'],s['y1'],s['E'],s['c']))
        # Stop early at 240 starts. The table supplies only the first site
        # and the onset of the representative in the one-cell proof.
        b=0;z=0j;d=1j;k=0;black={complex(p,q)}
        for i in range(e+4):
            v=z in black
            k=(k*2+int(v))&31
            if k==10 and i>=4:b+=1
            if b>239:break
            black.symmetric_difference_update({z})
            d*=1j if v else -1j;z+=d
        if b<225 or b>239:continue
        n+=1
        if c:
            # Take enough copies for every growing W interval to exceed
            # the saturation length of X. Compute the predicted time by
            # summing crossings. Only the certified one-site rays enter.
            w,loc,*_=replay(((p,q),),e)
            _,l=profile(w)
            cut=c
            def side(i):
                return -loc[i].real-loc[i].imag>=cut
            nn=sum(side(a+1)!=side(h-18) for a,h in l)
            a=104*b-23165+1
            j=(a+103)//104
            check(nn>=1)
            p-=2*j;q-=2*j;e+=104*j*nn
            extra.append((b,nn,j))
        bits=replay(((p,q),),e)[0]
        counts,intervals=profile(bits)
        check(counts[5]==b)
        a=104*b-23165+1
        v=min([(counts[r]-u*b-v,r)for r,(u,v)in target.items()if r>5]+
              [(e-sum(max(0,v-u+1-a)for u,v in intervals)-long('X',b,a),a)])
        result[b]=max(result.get(b,(-10**7,)),(v[0],v[1],p,q,e))
    print('compared',n,'long rays',extra)
    for b in range(225,240):
        print(b,*result.get(b,['absent']))
    print('single strictly better at',*[k for k in sorted(result)if result[k][0]>0])
    print('PASS')

if __name__=='__main__':test()
