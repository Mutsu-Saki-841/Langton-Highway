from ports import residue_table,need
from realize import run
from terminal import solve
def main():
    for k in range(4,9):
        xs=[120*104+i for i in sorted(residue_table(k))]
        bs=0
        for j in range(0,len(xs),20):
            yy=xs[j:j+20]
            e=sum(yy)+5000*(len(yy)+1)+(j%104)
            t,m,l=run(k,yy,e)
            need(t==e)
            bs+=t
        print('k',k,len(xs),'permitted residues covered. Total E',bs,flush=True)
    for e in range(250):
        v=solve(e)
        need(len(v)<=8 and all(sum(x)==e for x in v))
    print('PASS')
if __name__=='__main__':main()
