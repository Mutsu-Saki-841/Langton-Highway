"""Build FourFamilies from source in an isolated, temporary Lean search path."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
LOCAL = ('FourReplay', 'FourFamilies')


def order(formal):
    files = {}
    def visit(name):
        if name in files or name in ('Std','Init'):
            return
        source = (HERE if name in LOCAL else formal) / (name+'.lean')
        lines = source.read_text(encoding='utf-8').splitlines()
        for line in lines:
            if line.startswith("import "):
                for module in line.split()[1:]:
                    visit(module)
        files[name] = source
    visit(LOCAL[-1])
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lean',default='lean',help='Lean executable, version 4.30.0')
    parser.add_argument('--formal',type=Path,default=HERE.parents[2]/'formal',
                        help='directory of formal/*.lean')
    args = parser.parse_args()
    exe = shutil.which(args.lean)
    if not exe:
        raise SystemExit('Lean was not found. Supply --lean path/to/lean.')
    exe = str(Path(exe).absolute())
    files = order(args.formal.resolve())
    with tempfile.TemporaryDirectory(prefix='four-prices-') as name:
        directory = Path(name)
        env = {**os.environ, 'LEAN_PATH':name, 'LEAN_NUM_THREADS':'1'}
        def run(*args):
            job = subprocess.run([exe,*args],cwd=directory,env=env,text=True,
                                 encoding='utf-8',stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            if job.stdout:
                print(job.stdout.strip(),flush=True)
            if job.returncode:
                raise SystemExit(job.returncode)
            if 'sorry' in job.stdout:
                raise SystemExit('A placeholder was detected.')
            return job.stdout
        version = run('--version')
        if '4.30.0' not in version:
            print('Warning: these sources were tested on Lean 4.30.0.',flush=True)
        for module,path in files.items():
            print(f'Checking {path.name}',flush=True)
            shutil.copyfile(path,directory/path.name)
            reply = run('-j1','-o',module+'.olean',path.name)
            if module == 'FourFamilies':
                for target in ('all_prices','improves_ten'):
                    if 'Langton.Four.'+target not in reply:
                        raise SystemExit('Axiom report missing for '+target)
    print(f'PASS: {len(files)} source modules, no precompiled project objects used.')


if __name__ == '__main__':
    main()
