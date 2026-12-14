"""Replay the twenty high-cost collisions directly, using only initial cells."""
from arbitrary import *
import itertools
sys.path.insert(0,str(HERE.parents[1]/'tools'))
import placement

def main():
    if not __debug__:raise RuntimeError('enable assertions')
    checks=0
    for b,e,a,z,events in json.loads((DATA/'all_lengths.json').read_text())['events']:
        ls=sorted({6,19,20,21,104,e+104}|{v+i for l,h in events for v in (l,h) if v for i in (-1,0,1) if v+i>=6})
        seq=[]
        for mask,x,y in (a,z):
            g,m=meta(mask)
            width=int(g.split('x')[0])
            p=placement.query(m,x,y,width=width,lengths=ls)
            assert (p['N5'],p['E'])==(b,e)
            seq.append([p['N'+str(r)] for r in ls])
            for r,t in zip(ls,seq[-1]):
                expected=dict(kind='point',group=g,mask=f'0x{m:04X}',x=x,y=y)
                assert expected in solve(b,r,t,e)
                checks+=1
        for r,u,v in zip(ls,*seq):
            assert (u==v)==any(l<=r and (h is None or r<=h) for l,h in events),(r,b,e)
    print('PASS',checks,'observations at equality boundaries')
if __name__=='__main__':main()
