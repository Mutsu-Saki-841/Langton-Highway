"""Generate independent spot checks and exhaustive pilot recounts."""
from pathlib import Path
import os,sys,subprocess
from scan import HERE,PILOTS,ROW,parse,require,data
if __name__=='__main__':
    exe=Path(sys.argv[1]).resolve()
    archive=Path(sys.argv[2]) if sys.argv[2:] else HERE/'archive'
    q=PILOTS.read_bytes().replace(b'\r\n',b'\n')
    require(q==data())
    rows={}
    for src in sorted(archive.glob('part*.txt')):
        lines=src.read_text(encoding='ascii').splitlines()
        if not lines or not lines[-1].startswith('shard '):continue
        for s in lines[:-2]:
            j=int(s.split()[1])
            _,o,_,_,_,hi,_,v,t,x,y=parse(s,'group',j)
            require(j not in rows)
            rows[j]=f'{j} {o} {v} {t} {hi} {x} {y}\n'.encode()
    if len(sys.argv)<4:require(sorted(rows)==list(range(8609)))
    else:rows={k:rows[k] for k in sorted(rows)[:int(sys.argv[3])]}
    flags=(subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS) if os.name=='nt' else 0
    subprocess.run([exe,str(len(rows))],input=q+b''.join(rows.values()),check=True,creationflags=flags)
