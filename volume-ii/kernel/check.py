"""Rebuild the finite power theorem from the Lean 4.30.0 standard library.
All compiled objects live in a new temporary directory. No Mathlib, network
access, external proofs or additional computational trust are needed.
"""
from argparse import ArgumentParser
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
MODULES = ('Ant', 'Pump', 'Count', 'Codes', 'Groups', 'Bound', 'Reach', 'Radius', 'Power', 'Audit')
ALLOWED = {'propext', 'Quot.sound', 'Classical.choice'}
TOP = {'power', 'radius_bound', 'record_polynomial', 'radius_polynomial',
       'bounded_polynomial', 'pump', 'pump_of_keys'}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def check(lean):
    path = shutil.which(lean)
    if not path:
        raise SystemExit('Supply Lean 4.30.0 using --lean or PATH.')
    env = os.environ.copy()
    path = str(Path(path).resolve())
    version = subprocess.check_output([path, '--version'], cwd=ROOT, text=True, encoding='utf8')
    print(version.rstrip())
    require('version 4.30.0,' in version, 'expected exact Lean 4.30.0')
    require(set(MODULES) == {f.stem for f in ROOT.glob('*.lean')}, 'unregistered source file')
    with tempfile.TemporaryDirectory(prefix='highway-power-') as scratch:
        env['LEAN_PATH'] = scratch
        for name in MODULES:
            source = ROOT / f'{name}.lean'
            result = subprocess.run([path, '-o', str(Path(scratch) / f'{name}.olean'),
                                     source.name], cwd=ROOT, env=env, encoding='utf8',
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            report = result.stdout.strip()
            if report:
                print(report, flush=True)
            require(result.returncode == 0 and 'warning:' not in report and 'error:' not in report,
                    'compiler output for ' + name)
            require((Path(scratch) / f'{name}.olean').exists(), 'missing ' + name)
            print('OK', name, flush=True)
    audit = re.findall(r"'Langton\.Records\.([\w.]+)' depends on axioms: \[([^]]*)\]", report)
    require(len(audit) == 17, ('number of axiom checks', len(audit)))
    for identifier, names in audit:
        require(set(names.split(', ')) <= ALLOWED, (identifier, names))
    require(TOP <= {identifier.split('.')[-1] for identifier, names in audit}, 'missing main result')
    print('Rebuild complete. Axiom checks:', len(audit), 'Only:', ', '.join(sorted(ALLOWED)))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--lean', default='lean')
    check(parser.parse_args().lean)
