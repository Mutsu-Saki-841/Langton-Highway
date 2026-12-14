from tight import *
def start():
 labels,V=info()
 F=set(Path("advance/sharp/forbidden.txt").read_text().split())
 F0=F.copy();cmds=list(demand(V))
 for i in range(32):
    print("iter",i,len(F),flush=True)
    more,ties,ex=calls(F,V,cmds)
    if ties or ex:raise ValueError('unexpected')
    if not more:
       (P/'tightfilters.txt').write_text('\n'.join(sorted(F))+'\n')
       return
    F=reduce(F|more)
    bad={tuple(map(int,line.split()[:2]))for line in (P/'cert-bad.txt').read_text().splitlines()}
    if i==0 or i%7==0:cmds=list(demand(V))
    else:cmds=[t for t in demand(V)if t[:2]in bad]
if __name__=='__main__':start()
