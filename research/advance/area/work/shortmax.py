from shortfit import *
from fractions import Fraction
def search(k,r,lo,sav='shortmax',mx=70):
    forbidden=set()
    best=Fraction(lo)
    witness=None
    for t in range(mx):
        G=graph(forbidden)
        learnt,sol=probe(G,k,r,best.numerator,best.denominator,not witness)
        if sol:
            best,v,i,w=max(((Fraction(v[r-10],v[k-10]),v,i,w) for v,i,w in sol))
            witness=(v,i,w)
            print("witness",k,r,best,witness,flush=True)
        print(t,k,r,len(forbidden),max(map(len,forbidden),default=0),len(G[0]),len(learnt),len(sol),best,flush=True)
        if not learnt and not sol:break
        if len(forbidden)>800:break
        forbidden.update(learnt)
        (P/f'{sav}{k}-{r}.txt').write_text('\n'.join(sorted(forbidden,key=lambda s:(len(s),s))))
    return forbidden,witness
if __name__=='__main__':
 search(10,11,2)
 search(10,12,3)
 search(11,12,Fraction(3,2))
