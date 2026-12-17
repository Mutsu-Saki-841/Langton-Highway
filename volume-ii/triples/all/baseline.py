"""Rebuild the full ordered pair partition, without writing into the source tree."""
from pathlib import Path
import argparse,hashlib,gzip,tempfile,sys,os,subprocess
from work import need
from plan import make
def main():
    p=argparse.ArgumentParser(description=__doc__)
    root=Path(__file__).resolve().parents[3]
    if not (root/'research').is_dir(): root=root/'Langton-Highway'
    p.add_argument('--pair',type=Path,default=root/'research'/'advance'/'pair-audit')
    a=p.parse_args()
    flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
    with tempfile.TemporaryDirectory(prefix='triple-check-') as d:
        base=Path(d)/'pair-audit';base.mkdir()
        other=base.parent/'pair';other.mkdir()
        (other/'census.txt').write_bytes((a.pair.parent/'pair'/'census.txt').read_bytes())
        subprocess.run([sys.executable,'-B',a.pair/'pair_cover.py','--write',base/'parents.csv',
                        '--emit',base/'children.csv.gz'],check=True,creationflags=flags)
        for name in ['parents.csv','children.csv.gz']:
            def get(f):
                s=f.read_bytes()
                if name.endswith('.gz'):s=gzip.decompress(s)
                return s.replace(b'\r\n',b'\n')
            one=get(base/name);need(one==get(a.pair/name),name)
            print('matched',name,hashlib.sha256(one).hexdigest())
        make(base,None)
if __name__=='__main__':main()
