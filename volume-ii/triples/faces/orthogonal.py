"""The two different axes in the face audit. Validate all children.
Reads the same C records as resolve.py, selecting the complementary part.
"""
import sys,argparse
from pathlib import Path
import run,resolve
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'all'))
import complete as c
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('table',type=Path)
    p.add_argument('--generate',type=Path)
    p.add_argument('--check',type=Path)
    a=p.parse_args()
    para=resolve.exceptions(a.directory)
    records={};count=0
    for i in range(run.P):
        path=a.directory/f'{i:03}.txt'
        for row in path.read_text(encoding='ascii').splitlines()[:-1]:
            count+=1
            v=list(map(int,row[2:].split()))
            c.need(row.startswith('C ') and len(v)==18,row)
            key=tuple(v[:2])
            if abs(v[-6])==abs(v[-3]):
                c.need(para[key]==row)
                continue
            c.need(key not in records and key not in para)
            seed=tuple(v[6:12]);gaps=((v[-6],v[-5],1),(v[-3],v[-2],1))
            records[key]=(seed,gaps)
    c.need(len(para)+len(records)==count==1876)
    roots=[records[k] for k in sorted(records)]
    print('parallel',len(para),'orthogonal',len(roots),'total',count)
    inp=''.join(c.line(i,2,*s,*c.flat(g)) for i,(s,g) in enumerate(roots)).encode('ascii')
    rejects=[]
    body=c.proof(a.generate,a.table,inp)
    stats,h,v=c.validate(roots,body,a.check,a.table.name,rejects)
    print('partition',dict(stats),'peak bound',h,'sum of coefficients',v)
    c.need(not rejects,rejects[:10])
    print('All orthogonal certificates replayed.' if a.check else 'Only partition verified.')
if __name__=='__main__':main()
