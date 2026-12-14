"""Repeat the book's selected checks, not a substitute for all proofs. Standard library only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv,os,shutil,sys,subprocess
if sys.version_info<(3,10) or not __debug__:raise SystemExit('Python 3.10+ with assertions enabled is required.')
root=Path(__file__).resolve().parents[1]/'research'
cycles='five-other/narrow/cycles/'
checks=[
 ('3.6','strips/check_winding.py --census ../../data',''),
 ('6.7','budget/stability.py',''),
 ('7.9','budget/inverse.py --replay',''),
 ('14.6','compact-eight/check.py',''),
 ('20.8','wave/wave.py','certificate.txt'),
 ('20.8','wave/verify.py','independent.txt'),
 ('34.8',cycles+'growing.py','growing-check.txt'),
 ('34.8',cycles+'connect.py','connect-check.txt'),
 ('34.8',cycles+'independent.py --compare','independent-check.txt'),
 ('35.6','strips/eight/check_wakes.py',''),
 ('D','remainder/check_remainder.py',''),
 ('D','remainder/lower_profile.py',''),
 ('E.1','normal/check.py','check.txt'),
 ('E.3',cycles+'seven.py','seven-check.txt')
]
def onset():
 with (root/'advance/budget/data/onset-frontier.csv').open(encoding='utf-8-sig') as f:
  rows=[tuple(map(int,row)) for row in list(csv.reader(f))[1:]]
 # A tied maximum has a separate row for every witness.
 assert {row[0] for row in rows}==set(range(199))
 assert len({row[0] for row in rows if row[2]})==91
 last=-1
 for b in range(199):
  group=[row for row in rows if row[0]==b]
  high=group[0][1]
  assert all(row[1]==high and row[2]==int(high>last) for row in group)
  assert high>=last
  last=high
  if b>=194:assert group==[(b,12065,int(b==194),194,0x1413,0,16)]
 print('PASS 6.7: archived latest-entry frontier and plateau, including (0x1413, 0, 16).')
def replay():
 with TemporaryDirectory(prefix='highway-') as td:
  copy=Path(td)/'research'
  shutil.copytree(root,copy,ignore=shutil.ignore_patterns('tmp','__pycache__','.lake','run-all','*.exe','*.olean'))
  for name,line,log in checks:
   namefile,*args=line.split()
   script=copy/'advance'/namefile
   cwd=copy if namefile.startswith('budget/') else script.parent
   env=dict(os.environ,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8')
   env.pop('PYTHONPATH',None);env.pop('PYTHONOPTIMIZE',None)
   proc=subprocess.run([sys.executable,'-B',str(script),*args],cwd=cwd,env=env,stdout=subprocess.PIPE,encoding='utf8')
   if proc.returncode:print(proc.stdout[-1200:]);proc.check_returncode()
   if log:
    expected=(root/'advance'/Path(namefile).parent/log).read_text(encoding='utf-8-sig')
    if expected.splitlines()!=proc.stdout.splitlines():
     raise ValueError('Transcript mismatch: '+line)
   print('PASS',name,line,('= '+log if log else ''),flush=True)
if __name__=='__main__':
 onset()
 replay()
 print('Checked the listed records and examples. For E.2 run the boards group separately.')

