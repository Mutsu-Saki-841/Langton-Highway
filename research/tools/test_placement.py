"""Regression and direct comparison tests for placement.py (no C++ required)."""
from pathlib import Path
import gzip
from placement import query, trace, answer, require, defects, W

ROOT=Path(__file__).resolve().parents[1]

def compare(m,x,y,width=4,rs=(1,4,5,6,7,9,10,11,25,45)):
    s={(x+i%width,y+i//width) for i in range(16) if m>>i&1}
    got=query(m,x,y,width,rs)
    root=trace(s)
    expected=answer(root,rs)
    for r in rs:
        if r>=20:
            saved=bytes(root[4])+W*((r+103)//104)
            expected['N'+str(r)]=defects(saved,expected['E'],r)
    for k,v in expected.items():
        require(got[k]==v, (m,x,y,k,v,got[k]))
    return got

def main():
    require(not query(0xffff,10**50,-10**50)['active'],'inert')
    require(query(0,0,0)['N10']==4542,'blank')
    require(query(0x1176,-42,-15,lengths=(22979,))['N22979']==22875,'very long window')
    require(compare(0x1176,-42,-15)['N5']==466,'seven')
    require(compare(0xB2F3,-92,-75)['N10']==173750,'finite record')
    require(compare(0x8FB5,-863,-840)['E']==415670,'radius 863')
    for j in (7,9,17,27,260,510):
        compare(0x4238,-146-2*j,-117-2*j,rs=(5,10,11,25))
    n=10**70
    a=query(0x1176,-42-2*n,-15-2*n,lengths=(25,))
    require(a['N5']==466+n and a['N10']==10308+47*n and a['E']==22875+220*n,'huge short')
    b=query(0x4238,-146-20*n,-117-20*n,lengths=(45,))
    require(b['N5']==3060+63*n and b['N10']==61814+1324*n and b['E']==142388+6912*n,'huge long')
    # Exercise distinct profiles, in particular terminal passages that add
    # visits to a strip after onset. Direct simulation checks full words.
    picks={}
    with gzip.open(ROOT/'data'/'branches.csv.gz','rt',encoding='ascii') as f:
        next(f)
        for line in f:
            g,mask,x,y,_,_,_,_,_,_,a,_,_,L,k=line.rstrip().split(',')
            key=(g,a,L) if g=='4x4' else (g,)
            if key not in picks:picks[key]=tuple(map(int,(mask,x,y,k,g.split('x')[0])))
    for key,(m,x,y,k,w) in picks.items():
        result=compare(m,x-14*k,y-14*k,w)
        require(result.get('inserted')==7, (key,m,result))
    require(len(picks)==17,'branch and domain profiles')
    huge=10**65
    end=1040*huge+7502
    rs=(20,25,45,103,104,200,777,10**44,1040*huge+6381,end-1,end,end+200)
    t=query(0x4238,-164-20*huge,-135-20*huge,lengths=rs)
    for r in rs:
        if r>=104:
            wanted=180588+6912*huge-sum(max(0,1040*huge+a-r+1) for a in (6165,6925,6941,7501))
            require(t['N'+str(r)]==wanted,('jointly large',r))
    require(t['N20']==138197+2359*huge,'first phase-identified length')
    print('PASS. Direct and spliced computations agree across 17 profiles.')
    print('Additional tests include a separate residue prefix, the radius switch,')
    print('periodic visits after onset, shifts of 10^70 and windows beyond 10^68.')

if __name__=='__main__':
    main()
