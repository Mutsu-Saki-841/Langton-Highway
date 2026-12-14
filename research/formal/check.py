"""Compile every Lean source in a clean temporary directory. No Lake packages.

Usage: python formal/check.py [--lean path/to/lean] [--log build.txt]
Tested with Lean 4.30.0. The audit of axioms is printed last.
"""
import argparse
from graphlib import TopologicalSorter
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

SRC = Path(__file__).resolve().parent

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--lean', default='lean')
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--log', type=Path)
    args = ap.parse_args()
    binary = shutil.which(args.lean)
    if not binary:
        ap.error('Lean executable not found. Supply --lean with the path to Lean 4.30.0.')
    binary = str(Path(binary).absolute())
    env = dict(os.environ)
    env['PATH'] = str(Path(binary).parent) + os.pathsep + env.get('PATH','')
    env.pop('LEAN_SRC_PATH', None)
    output = []
    def emit(s):
        print(s, flush=True)
        output.append(s)
    with tempfile.TemporaryDirectory(prefix='ant-lean-') as temp:
        build = Path(temp).resolve()
        env['LEAN_PATH'] = str(build)
        def run(*args):
            p = subprocess.run([binary, *args], cwd=build, env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, encoding='utf-8', errors='replace')
            if p.stdout.strip():
                emit(p.stdout.strip())
            p.check_returncode()
            if 'sorryAx' in p.stdout or 'declaration uses' in p.stdout:
                raise RuntimeError('unexpected proof placeholder')
        run('--version')
        sources = sorted(SRC.glob('*.lean'))
        deps = {}
        for path in sources:
            shutil.copyfile(path, build/path.name)
            text = path.read_text(encoding='utf-8')
            if re.search(r'(?m)^\s*(axiom|sorry|admit|unsafe|extern)\b', text):
                raise RuntimeError(f'unsafe declaration or placeholder in {path}')
            deps[path.stem] = [name for name in re.findall(r'^import\s+(\w+)', text, re.M)
                               if name != 'Std']
        order = list(TopologicalSorter(deps).static_order())
        if set(order) != set(deps) or 'Audit' not in deps:
            raise RuntimeError('incomplete set of sources')
        order.remove('Audit')
        for name in order + ['Audit']:
            emit(f'Checking {name}.lean')
            run(f'-j{args.jobs}', '-o', name+'.olean', name+'.lean')
        emit(f'PASS. {len(sources)} modules built from source in an empty directory.')
    if args.log:
        args.log.write_text('\n'.join(output)+'\n', encoding='utf-8',newline='\n')

if __name__ == '__main__':
    main()
