"""Specialize the independently generated deterministic chains.
The node at a closing suffix is itself a branching suffix.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'record'/'replay'))
from emit import emit,build,W
def write(path,k=12):
    branch,edge=build(k)
    assert W[-k:] in branch
    out,hist=emit(k)
    assert out.count('  record(t-1,1,used);')==4*len(branch)
    assert out.count('t>=768')==4 and max(hist)<=40
    out=out.replace('t>=768','t>=728').replace('  record(t-1,1,used);','  safe(z,t); record(t-1,1,used);')
    path.write_bytes(out.encode('ascii'))
    print('branches',len(branch),'maximum chain',max(hist))
if __name__=='__main__':write(Path(sys.argv[1]))
