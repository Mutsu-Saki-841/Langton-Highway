"""Build the local forcing result with no existing olean files in a fresh dir."""
from pathlib import Path
import tempfile,os,shutil,subprocess,sys,argparse
base=Path(__file__).resolve().parent
src=base.parents[1]/'formal'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--lean',default='lean')
p.add_argument('--log',type=Path)
arg=p.parse_args()
lean=shutil.which(arg.lean)
if not lean:raise RuntimeError('Lean 4.30.0 required')
names=['Ant','Standard','ReplayWindows','GuardData','Guard','Collision','Forcing','Tracks','Axis','Boundary','MainGuard']
subprocess.run([sys.executable,'-B',str(base/'generate.py'),'--check'],check=True)
lines=[]
with tempfile.TemporaryDirectory(prefix='langton-local-') as td:
    dst=Path(td)
    env=os.environ.copy()
    env['PATH']=str(Path(lean).parent)+os.pathsep+env.get('PATH','')
    env['LEAN_PATH']=str(dst)
    env.pop('LEAN_SRC_PATH',None)
    def run(*args):
        r=subprocess.run([str(lean),*args],cwd=dst,env=env,stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
        if r.stdout:
            lines.append(r.stdout.strip())
            print(lines[-1],flush=True)
        r.check_returncode()
        if any(k in r.stdout for k in ('sorryAx','Lean.ofReduceBool','Lean.trustCompiler','warning:','error:')):
            raise RuntimeError('Check proof output')
    run('--version')
    for j,z in enumerate(names):
        old=(src if j<3 else base)/(z+'.lean')
        text=old.read_text(encoding='utf-8')
        if j>=3 and any(k in text for k in ('native_decide','sorry','unsafe ','axiom ','admit ')):
            raise ValueError('unexpected proof shortcut in '+z)
        shutil.copyfile(old,dst/old.name)
        lines.append('Building '+z)
        print(lines[-1],flush=True)
        run('-o',z+'.olean',z+'.lean')
for theorem in ('sharpForward','minimalWindow','coarseBound'):
    assert ("'Langton.Guard."+theorem+"' depends on axioms: [propext, Classical.choice, Quot.sound]") in lines[-1]
lines.append('PASS. All three terminal theorem dependency lists contain only standard Lean axioms.')
if arg.log:arg.log.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
print(lines[-1])
