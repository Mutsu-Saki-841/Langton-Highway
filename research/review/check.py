"""Offline checks of the Langton review bundle. Python >=3.10, without -O.
Run from the unpacked root. No command modifies the supplied tables.
A successful replay is restricted to the named checks. See AUDIT.md.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, os, pathlib, shlex, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from expected import verify

HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parent

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def files():
    names=set()
    for line in (ROOT/'REVIEW-SHA256SUMS').read_text(encoding='utf8').splitlines():
        v,name=line.split('  ',1)
        p=pathlib.PurePosixPath(name)
        if name in names or p.is_absolute() or '..' in p.parts or '\\' in name:
            raise ValueError('invalid manifest entry '+name)
        names.add(name)
        target=ROOT/name
        if not target.resolve().is_relative_to(ROOT) or digest(target)!=v:
            raise ValueError('checksum mismatch '+name)
    if not {'review/check.py','output/pdf/langton-thesis-cn-review.pdf',
            'advance/thesis-cn/main.tex','advance/prescribe/total.py','SHA256SUMS'}<=names:
        raise ValueError('incomplete manifest')
    with (HERE/'receipts.tsv').open(encoding='utf8',newline='') as log:
        rows=list(csv.DictReader(log,delimiter='\t'))
    for i,((group,cmd),row) in enumerate(zip(plan(),rows,strict=True),1):
        if (row['id'],row['group'],row['command'],row['exit'])!=(str(i),group,' '.join(cmd),'0'):
            raise ValueError(f'unexpected test record {i}')
        if 'review/'+row['log'] not in names or digest(HERE/row['log'])!=row['output_lf_sha256']:
            raise ValueError(f'log mismatch {i}')
        if row['extra_check']=='1' and not verify(cmd,(HERE/row['log']).read_text(encoding='utf8')):
            raise ValueError(f'missing example check {i}')
    print('PASS',len(names),'listed files, SHA-256. Extra local files are ignored.')
    print('PASS',len(rows),'records and their logs match the plan.')

def plan():
    group=None
    for line in (HERE/'checks.txt').read_text(encoding='utf8').splitlines():
        s=line.strip()
        if not s or s.startswith('#'):continue
        if s.startswith('[') and s.endswith(']'):
            group=s[1:-1]
            continue
        if not group:raise ValueError(s)
        yield group,shlex.split(s)

def execute(command,folder):
    env=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1',
             PYTHONUTF8='1',PYTHONUNBUFFERED='1')
    env.pop('PYTHONOPTIMIZE',None)
    env.pop('PYTHONPATH',None)
    start=time.monotonic()
    p=subprocess.run(command,cwd=folder,env=env,stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT)
    return p.returncode,p.stdout.decode('utf8',errors='replace').replace('\r\n','\n'),round(time.monotonic()-start,2)

def main():
    steps=list(plan())
    groups=list(dict.fromkeys(g for g,c in steps))
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('groups',nargs='*',help='files, '+', '.join(groups)+' or all')
    p.add_argument('--list',action='store_true')
    p.add_argument('--jobs',type=int,default=1,choices=range(1,9))
    p.add_argument('--log',type=pathlib.Path,help='new directory for output and a JSON index')
    p.add_argument('--zig',type=pathlib.Path,help='Zig executable in place of c++')
    p.add_argument('--cxx',default=os.environ.get('CXX','c++'),help='C++ compiler path')
    a=p.parse_args()
    if not __debug__ or sys.version_info<(3,10):p.error('use Python >=3.10 with assertions enabled')
    selected=a.groups or (['all'] if a.list else ['files','quick'])
    if set(selected)-set(['files','all']+groups):p.error('unknown group, run --list')
    todo=[(g,c) for g,c in steps if g in selected or 'all' in selected]
    if a.list:
        print('files  SHA-256 of every listed release file')
        for g,c in todo:print(g,' '.join(c))
        return
    if a.log:
        a.log=a.log.resolve()
        a.log.mkdir(parents=True,exist_ok=False)
    if 'files' in selected or 'all' in selected:files()
    if not todo:return
    with TemporaryDirectory(prefix='langton-review-') as scratch:
        temp=pathlib.Path(scratch)
        suffix='.exe' if os.name=='nt' else ''
        exe=temp/('replay'+suffix)
        compiler=[str(a.zig.resolve()),'c++'] if a.zig else [a.cxx]
        def build(path,name):
            args=['-std=c++17','-O3']+([] if os.name=='nt' else ['-pthread'])
            subprocess.run(compiler+args+[str(ROOT/path),'-o',str(temp/(name+suffix))],
                           cwd=temp,check=True)
        if any('@replay' in c for g,c in todo):
            build('advance/link/replay.cpp','replay')
        if any('@bench' in c for g,c in todo):
            build('advance/budget/budget.cpp','budget')
            build('advance/budget/review.cpp','reviewer')
            subprocess.run([sys.executable,'-B','advance/budget/review.py','--prepare',
                            '--scratch',str(temp/'review')],cwd=ROOT,check=True)
        subst={'@replay':str(exe),'@bench':str(temp)}
        def run(item):
            idx,(group,cmd)=item
            cmd=cmd[:]
            f=ROOT/cmd[0]
            if not f.resolve().is_relative_to(ROOT) or f.suffix!='.py':raise ValueError(cmd)
            source=' '.join(cmd)
            folder=ROOT if cmd[0].startswith('advance/budget/') else f.parent
            cmd=[sys.executable,'-B',str(f)]+[subst.get(x,x) for x in cmd[1:]]
            rc,out,seconds=execute(cmd,folder)
            out=out.replace(str(ROOT),'<root>').replace(sys.executable,'<python>')
            compared=False
            if rc==0:
                try:
                    compared=verify(shlex.split(source),out)
                except (ValueError,KeyError,IndexError,TypeError) as exc:
                    rc=101
                    out+=f'\nNumerical check failed: {exc}\n'
            name=f'{idx:03}_{group}_{f.stem}.txt'
            if a.log:(a.log/name).write_text(out,encoding='utf8',newline='\n')
            msg=(out.strip().splitlines() or [''])[ -1 ][:148]
            print('PASS' if rc==0 else 'FAIL',group,source,f'({seconds}s)',msg,flush=True)
            if rc:print(out[-2400:],flush=True)
            return dict(group=group,command=source,exit=rc,seconds=seconds,log=name,numerical=compared,
                        stdout_sha256=hashlib.sha256(out.encode('utf8')).hexdigest())
        with ThreadPoolExecutor(max_workers=a.jobs) as pool:
            rows=list(pool.map(run,enumerate(todo,1)))
        if a.log:(a.log/'index.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        bad=[x['command'] for x in rows if x['exit']!=0]
        if bad:raise SystemExit('Failed checks: '+', '.join(bad))
        print('PASS',len(rows),'commands. This does not rebuild all enumerations or Lean proofs.')

if __name__=='__main__':main()
