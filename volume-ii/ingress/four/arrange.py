"""Generate or inspect the one-contact extension of the 44 heads."""
import argparse,struct,sys,gzip,subprocess,hashlib,os
from pathlib import Path
from collections import Counter
from heads import heads,need
HERE=Path(__file__).resolve().parent
def sha(s):return hashlib.sha256(s).hexdigest()
def ext(b):return b+'.exe' if os.name=='nt' else b
def binary(text):
    groups=list(heads())
    tables=[bytearray(),bytearray()]
    n=Counter();events=set()
    group=-1;m=-1;z=0;prev=None
    for r in text.splitlines():
        i,v,k,c,d,x,y,a,b,h,p,q,t=map(int,r.split())
        j,l,u,w,C,D=groups[i]
        need((u,w,C,D)==(p,q,c,d) and t>=312)
        need(a in [-2,-1,0,1,2] and (b,h)==((2,h) if a else (0,0)))
        if group!=i:
            need(i==group+1 and v==k==0 and (i==0 or z==22))
            group=i;z=0;m=-1
        if v==m:
            need(prev and k==prev[2]+1 and not prev[5])
            need(abs(x-prev[3])==abs(y-prev[4])==2)
        else:
            need(v==m+1 and not k and (not z or prev[5]))
            m+=1
        if a:
            f=lambda s,t:(1 if a>0 else -1)*(s+(1 if abs(a)==1 else -1)*t)
            need(h>=11+max(0,f(c,d),f(p,q)) and f(x,y)>=h+14)
            z+=1
        v0=(p,q,c,d,x,y)
        need(v0 not in events)
        events.add(v0)
        prev=(i,v,k,x,y,a)
        tables[int(a!=0)].extend(struct.pack('<10h',c,d,x,y,a,b,h,p,q,0))
        n['depth']=max(k,n['depth']);n['time']=max(t,n['time'])
    need(group==43 and z==22)
    need(list(map(len,tables))==[39970*20,968*20])
    return tables,n
def run(dest):
    seed=''.join(' '.join(map(str,x))+'\n' for x in heads()).encode('ascii')
    need(seed== (HERE/'heads.txt').read_bytes().replace(b'\r\n',b'\n'))
    raw=subprocess.check_output([str((dest/ext('base')).resolve())],input=seed)
    return subprocess.check_output([str((dest/ext('plan')).resolve())],input=raw).replace(b'\r\n',b'\n')
def table():return gzip.decompress((HERE/'coordinates.txt.gz').read_bytes())
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path,nargs='?')
    p.add_argument('--make',action='store_true');p.add_argument('--fresh',action='store_true')
    a=p.parse_args()
    if a.make or a.fresh:
        text=run(a.dest)
        binary(text)
        if a.make:(HERE/'coordinates.txt.gz').write_bytes(gzip.compress(text,compresslevel=9,mtime=0))
        need(text==table())
    t=table()
    tables,n=binary(t)
    print('coordinates',sha(t),n)
    for i,row in enumerate(tables):
        print('table',i,len(row)//20,sha(row))
        if a.dest:(a.dest/f'd{i}.bin').write_bytes(row)
if __name__=='__main__':main()
