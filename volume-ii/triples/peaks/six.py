"""Recover the six-turn contestant G independently of the four earlier ones."""
import hashlib,argparse
from pathlib import Path
import players
from sections import ROOT,need,f
from envelope import G0
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exe',type=Path)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    players.BASE['G']=(*G0,504386,46,33580,'inner-0720-deferred')
    v,q,txt=players.records('G')
    need(v.grad==(24012,0,0) and v.de==(33580,0,0) and len(v.live)==4)
    need(all(u==(2392,0,0) and h>119 for h,u in v.live))
    need(max(v.wheel[0])==51 and max(v.fixed)==343)
    opts=(0,1,2,5,14,22,23,46,80)
    widths=tuple(range(1,142))+(363,364,365,1411,16384,65535,85001,100000,10000000)
    tests=[(players.sites('G',t),players.calc('G',t),widths) for t in opts]
    rows,footer,key=players.run(a.exe,tests)
    base=rows[0][4:49];growth=[y-x for x,y in zip(base,rows[1][4:49],strict=True)]
    need(list(q.value)==list(base[4:21])+[rows[0][49],rows[0][143]])
    need(q.prices[0]==tuple(growth[4:20]))
    for n,(e,j,dx,dy,*values) in zip(opts,rows,strict=True):
        need(e==v.entry+v.de[0]*n==players.calc('G',n))
        need(all(x+y*n==z for x,y,z in zip(base,growth,values[:45],strict=True)))
        need(all(f.predict(v,r,(n,0,0))[1]==z for r,z in zip(widths,values,strict=True) if r>=46))
        need(values[4]==11248+604*n and values[65]==426004+24005*n)
        print(n,e,dx,dy,'N5/6/9/21/66',*(values[t-1] for t in [5,6,9,21,66]))
    raw=('G '+' '.join(map(str,list(base)+growth))+'\n').encode('ascii')+txt+b'\n'
    if a.out:a.out.write_bytes(raw)
    else:need((ROOT/'G.txt').read_bytes().replace(b'\r\n',b'\n')==raw)
    print(footer,key)
    print('ray table sha256',hashlib.sha256(raw).hexdigest())
if __name__=='__main__':main()
