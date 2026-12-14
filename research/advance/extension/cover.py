"""Stream the actual compressed menus to the alternate arithmetic verifier."""
from pathlib import Path
import zipfile,gzip,sys,tempfile,runpy,subprocess,shutil
HERE=Path(__file__).resolve().parent
DATA=HERE/'data'
def main(checker,square,extra,*modes):
    if not __debug__:raise RuntimeError('enable assertions')
    reports=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'blank.csv'
        path.write_bytes(runpy.run_path(str(HERE.parent/'coverage/audit.py'))['inactive']())
        for name in modes or ('ceiling','extra','square'):
            with tempfile.TemporaryFile() as f:
                if name=='ceiling':
                    with gzip.open(DATA/'extra_ceiling.csv.gz','rb') as h:shutil.copyfileobj(h,f)
                else:
                    with zipfile.ZipFile(DATA/(name+'_exact.zip')) as z:
                        files=z.namelist()
                        assert files==sorted(set(files),key=lambda x:int(x[:-4]))
                        for entry in files:f.write(z.read(entry))
                f.seek(0)
                d=square if name=='square' else extra
                s=subprocess.check_output([str(Path(checker).resolve()),name,d,str(path)],stdin=f).decode('ascii').replace('\r','')
                print(name+'\n'+s,flush=True)
                reports.append(name+'\n'+s)
    if not modes:
        payload='\n'.join(reports)
        target=DATA/'coverage.txt'
        if target.exists():assert payload==target.read_text(encoding='ascii')
        else:target.write_text(payload,encoding='ascii',newline='\n')
if __name__=='__main__':main(*sys.argv[1:])
