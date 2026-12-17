"""Run (or simply check) every fourth-contact extension in one family."""
from pathlib import Path
import sys,os,argparse
from arrange import HERE,ext
sys.path.insert(0,str(HERE.parents[1]/'triples'/'all'))
import work
PLANS=[
    (39970,'002bb50bd81f548dc16f2e8cc36214537582565ab39108d671ae80bc6aef1a68'),
    (968,'02a8dc382b38f38f83b85da042b6328087421f61e4d31df5115782b686c76895')]
work.plans=PLANS
PARTS={'near':32,'outer':24,'inner':24,'planes':32}
FAMILY={'near':'points','outer':'sweep','inner':'sweep','planes':'surface'}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('family',nargs='*')
    p.add_argument('--bin',type=Path);p.add_argument('--out',type=Path,default=HERE)
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int)
    a=p.parse_args()
    for k in a.family or PARTS:
        sys.argv=[sys.argv[0],'points' if k=='near' else k,str(a.out/k),str(PARTS[k]),'--jobs',str(a.jobs),
                  '--start',str(a.start),'--stop',str(a.stop or PARTS[k])]
        if a.bin:sys.argv+=['--exe',str(a.bin/ext(FAMILY[k])),'--plans',str(a.bin)]
        work.main()
if __name__=='__main__':main()
