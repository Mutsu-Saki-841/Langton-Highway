"""Build the union of the radius, joint, extension and count closures.

This entry point checks every named result from this directory. Each
shared batch runs only once. Use --mode sample for the small witnesses,
--mode proofs for the conditional deductions, or --mode all --replay for
the closed result including every exhaustive calculation.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'extension'))
sys.path.insert(0,str(HERE/'corners'))
import count_check
import extra_check
import joint_check
import radius_check as rp

check,PRE=rp.check,rp.PRE
co=count_check.co
BRANCHES=(joint_check,extra_check,count_check)
SCOPES=(HERE,co.HERE,co.pc.HERE,extra_check.HERE)
RUNS={**joint_check.RUNS,**extra_check.RUNS,**count_check.RUNS}
NATIVE=set.union(*(set(branch.NATIVE) for branch in BRANCHES))
MODES={mode:tuple(dict.fromkeys(root for c in BRANCHES for root in c.MODES[mode]))
       for mode in ('sample','proofs','all')}


def kernels_for(mode,part):
    if part:
        key=part.split('Part')[0]
        for branch in BRANCHES:
            if key in branch.RUNS:return branch.kernels_for(mode,part)
        raise ValueError('Unknown batch '+part)
    # The same plugin is used for calculations throughout the unified run.
    return tuple(dict.fromkeys(k for c in BRANCHES for k in c.kernels_for('all',None)))


def local_files(aux):
    co.local_files(aux)
    for path in extra_check.HERE.glob('*.lean'):
        if (aux/path.name).exists():raise ValueError('Ambiguous name '+path.name)
        shutil.copyfile(path,aux/path.name)
    return []


def generator(key):
    if key in joint_check.RUNS:return joint_check.generate_group(key)
    if key in extra_check.RUNS:return extra_check.generate_group(key)
    return co.generate_group(key)


def generate(work,mode,part=None):
    roots=[part] if part else list(MODES[mode])
    gens={'Local':local_files,**{key:generator(key) for key in RUNS}}
    kernels=kernels_for(mode,part)
    order,groups=check.materialize(work,[*kernels,*roots],gens,NATIVE,part)
    if part:
        required=[part+'_ok']
    else:
        required=[]
        for name in order:
            path=work/(name+'.lean')
            if name in RUNS:
                required.append(name+'_ok')
            elif name in ('ExCostExamples','ExCostTicksData') or any(
                    (root/path.name).is_file() for root in SCOPES):
                required.extend(rp.module_theorems(path))
        if 'RadiusPartition' in order:
            required.extend(['Sensor.pump','Sensor.pumpRight'])
    if len(set(required))!=len(required):
        raise ValueError('Duplicate term in the unified audit.')
    check.print_axioms(work,roots,required)
    return order,groups,required


def expected(groups):
    allow={}
    for branch in BRANCHES:
        for key,names in branch.expected(groups).items():
            if key in allow and allow[key]!=names:
                raise ValueError('Inconsistent dependency sets for '+key)
            allow[key]=names
    return allow


def audit(report,required,groups):
    parsed,native=check.read_axioms(report,required)
    if set(parsed)!={PRE+key for key in required}:
        raise ValueError('Unexpected terms in the unified audit.')
    allow=expected(groups)
    for key in required:
        got=parsed[PRE+key]-check.STANDARD
        want=allow.get(key,set())
        if got!=want:
            raise ValueError(f'Bad dependencies in {key}: extra {got-want}, missing {want-got}')
    return native


class Builder(rp.Builder):
    audit=staticmethod(audit)
    native_modules=NATIVE

    def __init__(self,work,options):
        super().__init__(work,options)
        self.kernels=kernels_for(options.mode,options.part)

    def build(self,order,groups):
        bypart={item:key for key in RUNS for item in groups[key]}
        done=set()
        for name in order:
            if name in done:continue
            if name in bypart and not self.opts.part:
                key=bypart[name]
                units=groups[key]
                self.message(f'Starting {len(units)} independent {key} checks')
                with ThreadPoolExecutor(self.opts.jobs) as pool:
                    list(pool.map(self.compile,units))
                done.update(units)
            else:
                self.compile(name)
                done.add(name)
                if name==self.kernels[-1]:self.link()
        if done!=set(order):raise ValueError('Incomplete unified build.')


if __name__=='__main__':check.main(MODES,generate,Builder,__doc__)
