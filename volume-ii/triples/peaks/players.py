"""Independent replays and the table for four three-site families.
Only four original records are needed to build the table. Their
optimality needs the entire cover, radius and window comparisons.
"""
import argparse,subprocess,gzip,hashlib,sys
from pathlib import Path
from collections import Counter
import sections
from sections import f,need,ROOT
from uniform import CHAMPS
from project import write
from precision import parse
BASE={
 'A':(*CHAMPS[0],439744,46,32660,'inner-0090-deferred'),
 'B':(*CHAMPS[1],297423,46,32660,'inner-0092-deferred'),
 'C':(-299,-274,-476,-84,-243,140,970254,0,0,'spaces-0000-deferred'),
 'D':(-301,-276,-444,-120,-206,102,715594,2,832,'spaces-0000-deferred')}
def sites(k,n):
    b=BASE[k]
    return tuple(x-b[7]*n if j<4 else x for j,x in enumerate(b[:6]))
def calc(k,n):return BASE[k][6]+BASE[k][8]*n
def selected(tag,folder,parse):
    s=BASE[tag]
    data=gzip.decompress((folder/(s[-1]+'.txt.gz')).read_bytes()).splitlines()[1:-1]
    v=[row for row in data if int(row.split()[8])==s[6]]
    need(len(v)==1)
    return parse(v[0]),v[0]
def run(exe,tests):
    cmd=(''.join(' '.join(map(str,(*s,e,len(r),*r)))+'\n' for s,e,r in tests)).encode()
    out=subprocess.run([exe.resolve()],input=cmd,stdout=subprocess.PIPE,
                       creationflags=sections.flags,check=True).stdout.replace(b'\r\n',b'\n')
    *rows,footer=out.splitlines()
    need(len(rows)==len(tests) and footer.split()[:2]==[b'verified',str(len(tests)).encode()])
    return [tuple(map(int,row.split())) for row in rows],footer.decode(),hashlib.sha256(cmd+out).hexdigest()
def records(k,ratings=ROOT/'ratings',folder=ROOT.parent/'spectrum'/'forms'):
    p,line=selected(k,folder,lambda x:f.parse(x.decode()))
    v,_=selected(k,ratings,parse)
    need(p[:6]==v[:6] and p.live==v.live and p.grad==v.grad)
    return p,v,line
def sample(exe,out):
    raw=b'';players={}
    opts={'A':[0,1,22,23,24,25,26,129],'B':[0,1,25],
          'C':[0],'D':[0,1,543,566,589,612]}
    quests=tuple(range(1,142))+(1024,1411,65536,69620,72003,81001,99500,100000,10000000)
    tests=[(sites(k,n),calc(k,n),quests) for k in BASE for n in opts[k]]
    replies,tail,checksum=run(exe,tests)
    it=iter(replies)
    for k in BASE:
        p,v,text=records(k)
        base=[];growth=[0]*45
        for n in opts[k]:
            e,j,dx,dy,*nr=next(it)
            need(e==calc(k,n) and e==p.entry+n*p.de[0])
            need(all(f.predict(p,r,(n,0,0))[1]==z for r,z in zip(quests,nr) if r>=46))
            if not n:
                base=nr[:45]
                need(nr[4:21]+[nr[45],nr[139]]==list(v.value))
            elif n==1:
                growth=[a-b for a,b in zip(nr[:45],base)]
                need(growth[4:20]==list(v.prices[0]))
            need(all(z==a+b*n for z,a,b in zip(nr[:45],base,growth)))
            print(k,n,'E',e,'drift',dx,dy,'N5,6,9,21,66',*(nr[j-1] for j in [5,6,9,21,66]))
        # Affineness through 45 follows by insertion plus the growth
        # of the live runs. No extrapolation from two measurements.
        need(all(h>=119 for h,c in p.live))
        raw+=(k+' '+' '.join(map(str,base+growth))+'\n').encode()+text+b'\n'
        players[k]=(p,base,growth)
    b,a,g=players['A']
    other,h,j=players['B']
    c,fc,dc=players['C']
    d,fd,dd=players['D']
    need(g==j and all(x>y+2*z for x,y,z in zip(a[4:],h[4:],g[4:])))
    need(b.wheel==other.wheel and sorted(b.live)==sorted((x+2*y[0],y) for x,y in other.live))
    need(b.entry>other.entry+2*other.de[0]+sum(b.fixed))
    need(fc[4]==24319 and all(x+23*y>z for x,y,z in zip(a[5:],g[5:],fc[5:])))
    need(max(b.fixed)==120 and max(b.wheel[0])<=85 and not any(b.wheel[1:]))
    need(d.de==(832,0,0) and d.grad==(0,0,0) and max(d.fixed)==6569)
    need(len(d.live)==8 and all(w==(104,0,0) for h,w in d.live))
    need(a[4]==9233 and g[4]==603)
    if out:out.write_bytes(raw)
    else:need((ROOT/'four.txt').read_bytes().replace(b'\r\n',b'\n')==raw)
    print(tail,checksum)
    print('small table sha256',hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exe',type=Path)
    p.add_argument('--out',type=Path)
    a=p.parse_args();sample(a.exe,a.out)
if __name__=='__main__':main()
