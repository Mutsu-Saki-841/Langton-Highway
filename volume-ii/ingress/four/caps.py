"""Explicit finite-record constants read from the 112 verified shards.
Run verify.py first to check the partition, headers and the extra trees.
"""
from verify import HERE, PARTS, need, c

def main():
    best=0
    for k,n in PARTS.items():
        E=H=C=0
        for i in range(n):
            path=HERE/k/f'{i:04d}.txt'
            _,_,h,e,roots,_,_=c.audit_shard(k,i,path)
            E=max(E,e)
            H=max(H,h)
            C=max(C,(e+5*h+1)//2)
        print(k,'primary max E',E,'H',H,'max by shard',C)
        best=max(best,C)
        E=H=C=0
        for i in range(n):
            path=HERE/'deferred'/f'{k}-{i:04d}.txt'
            if not path.is_file():continue
            for row in path.read_text(encoding='ascii').splitlines():
                v=row.split()
                need(v[0] in ('input','total','L','P','B'))
                if v[0] in ('P','B'):
                    e=int(v[2])
                    h=sum(map(int,v[7::3])) if v[0]=='B' else 0
                    need(0<=h<=e and (v[0]=='P' or len(v)==5+3*int(v[3])))
                    E=max(E,e);H=max(H,h);C=max(C,(e+5*h+1)//2)
        print(k,'deferred max E',E,'H',H,'max by leaf',C)
        best=max(best,C)
    print('K4 at most',best,'+ 53 + 39 + 198 =',best+290)
if __name__=='__main__':main()
