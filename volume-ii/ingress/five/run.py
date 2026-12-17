"""Build or audit one complete progression partition of the fifth contact."""
from pathlib import Path
import sys,os,argparse
from prepare import HERE,read_plans
sys.path.insert(0,str(HERE.parents[1]/'triples'/'all'))
import work
PLANS=work.plans=read_plans()
PARTS={'near':1024,'outer':768,'inner':1536,'planes':2048,'spaces':192}
FAMILY={'near':'points','outer':'sweep','inner':'sweep','planes':'surface','spaces':'surface'}
def ext(exe):return exe+('.exe' if os.name=='nt' else '')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('families',nargs='*')
    p.add_argument('--bin',type=Path)
    p.add_argument('--plans',type=Path)
    p.add_argument('--out',type=Path,default=HERE)
    p.add_argument('--jobs',type=int,default=1)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int)
    a=p.parse_args()
    for k in a.families or PARTS:
        sys.argv=[sys.argv[0],'points' if k=='near' else k,str(a.out/k),str(PARTS[k]),
                  '--jobs',str(a.jobs),'--start',str(a.start),'--stop',str(a.stop or PARTS[k])]
        if a.bin:sys.argv+=['--exe',str(a.bin/ext(FAMILY[k])),'--plans',str(a.plans or a.bin)]
        work.main()
if __name__=='__main__':main()
