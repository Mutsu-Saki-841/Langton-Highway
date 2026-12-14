"""Audit the archived 29-unit trajectory replay or reproduce it in a new folder.

  python -B review/census.py                 # compare both sets of receipts
  python -B review/census.py --prepare DIR   # restore inputs, run 23 controls
                                             # and re-collate archived units
  python -B review/census.py --rebuild DIR   # restore and replay all 29 units
  python -B review/census.py --compare DIR/tmp/audit
The last two build modes require a C++17 compiler and Node.js 18+.
No network access. The requested new directory and its logs are kept.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BASE=ROOT/'audit'
RUN=HERE/'census'

def require(cond,reason):
    if not cond: raise ValueError(reason)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def data(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        src=csv.DictReader(f)
        rows=list(src)
        keys=src.fieldnames
    require(len(rows)==29 and len(keys)==23 and len(set(keys))==23,'unit dimensions')
    require(all(z['status']=='PASS' and len(z)==23 and all(z[k] is not None for k in keys) for z in rows),'unit status or row length')
    require(len(set(z['unit'] for z in rows))==29,'unit duplication')
    return {z['unit']:z for z in rows}

def compare(location):
    first=table(BASE/'verified.csv')
    other=table(location/'verified.csv')
    require(first.keys()==other.keys(),'different units')
    drop={'threads','seconds'}
    for unit,a in first.items():
        b=other[unit]
        require(a.keys()==b.keys(),'column names')
        require(int(b['threads'])>0 and float(b['seconds'])>=0,'execution fields')
        for key in a.keys()-drop:
            require(a[key]==b[key],(unit,key,a[key],b[key]))
    print('PASS 29 units x 21 exact fields, excluding threads and seconds.')
    if (location/'all.csv').is_file():
        require(table(location/'all.csv')==other,'raw to canonical rows')
    def summary(folder):
        s=data(folder/'summary.json')
        require(s['status']=='PASS' and s['units']==29,'incomplete summary')
        require(s.pop('canonicalCsvSHA256')==sha(folder/'verified.csv'),'CSV checksum')
        require(s['checkCppSHA256']==sha(BASE/'check.cpp'),'checker checksum')
        return s
    a,b=summary(BASE),summary(location)
    require(a==b,'summary differs')
    require(b['cases']==b['near']+b['extra']+b['rays']==251972862,'counts')
    require(b['replayed_steps']==1727756947188 and b['S_plus_104_sum']==4056474277912,'step accounting')
    require(data(BASE/'published.json')==data(location/'published.json'),'published tables')
    print('PASS summaries, local table checks and recorded digests.')
    print('placements',b['cases'],'steps after first contact',b['replayed_steps'],'radial keys',b['radial_keys'])

def rebuild(path,full,opt):
    path=path.resolve()
    path.mkdir(parents=True,exist_ok=False)
    for name in ('audit','counts','data'):
        shutil.copytree(ROOT/name,path/name)
    def run(cmd,**options):
        subprocess.run(cmd,cwd=path,check=True,**options)
    run([sys.executable,'-B',str(ROOT/'tools/units.py'),'--restore','tmp'])
    dest=path/'tmp/audit'
    dest.mkdir()
    exe=dest/('check.exe' if os.name=='nt' else 'check')
    cc=[str(opt.zig.resolve()),'c++'] if opt.zig else [opt.cxx]
    run(cc+['-O3','-std=c++17']+([] if os.name=='nt' else ['-pthread'])+['audit/check.cpp','-o',str(exe)])
    with (dest/'probes.csv').open('wb') as out:
        run([opt.node,'audit/probes.cjs'],stdout=out)
    require((dest/'probes.csv').read_text().splitlines()==(BASE/'probes.csv').read_text().splitlines(),'probe results')
    print('PASS two clean and 21 corrupted input controls (3 x 5 units).',flush=True)
    if full:
        with (dest/'all.csv').open('wb') as out,(dest/'run.log').open('wb') as err:
            run([str(exe),str(opt.jobs),'all'],stdout=out,stderr=err)
    else:
        print('Re-collating archived all.csv only. No full trajectory replay.',flush=True)
        shutil.copyfile(RUN/'all.csv',dest/'all.csv')
    with (dest/'verified.csv').open('wb') as out,(dest/'summary.json').open('wb') as err:
        run([opt.node,'audit/collate.cjs','tmp/audit/all.csv'],stdout=out,stderr=err)
    with (dest/'published.json').open('wb') as out:
        run([opt.node,'audit/published.cjs','tmp/audit/summary.json'],stdout=out)
    compare(dest)

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--compare',type=Path)
    g.add_argument('--prepare',type=Path)
    g.add_argument('--rebuild',type=Path)
    p.add_argument('--jobs',default=4,type=int)
    p.add_argument('--zig',type=Path)
    p.add_argument('--cxx',default=os.environ.get('CXX','c++'))
    p.add_argument('--node',default='node')
    opt=p.parse_args()
    if not __debug__ or sys.version_info<(3,10):p.error('Python 3.10+ with assertions required')
    if not 1<=opt.jobs<=64:p.error('--jobs must be 1..64')
    if opt.prepare or opt.rebuild:rebuild(opt.prepare or opt.rebuild,bool(opt.rebuild),opt)
    else:compare(opt.compare or RUN)

if __name__=='__main__':main()
