"""Audit MainNine and its entire project source closure using Lean 4.30.0.

Use --list to inspect the dependency order without a Lean installation.
The --replay option runs leanchecker --fresh after the clean build.
"""
from __future__ import annotations
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
SOURCES = (HERE, HERE.parent/"lean-entry", HERE.parent/"lean13",
           HERE.parent/"lean", PROJECT/"formal")
NATIVE = "theorem dictionary_size : dictionary.eraseDups.length = 84 := by native_decide"
KERNEL = "set_option maxHeartbeats 50000000 in\n"+NATIVE.replace("native_decide","decide")
STANDARD = {"propext","Classical.choice","Quot.sound"}
MAIN = ("descent attraction zeroNine quietIffNine sameLast sharpZeroRange "
        "sharpLastRange bound admissibleIff exactMaximum uniqueMaximum uniformEntryIff allLengths").split()
AUX = ("seedNodes validNodes avoidAxial forcedDrift marker allReturns hasReturn "
       "chainStart checkE checkFour Often.entry afterThree viaDescent fiveEntry "
       "shortSharp singleNine fiveSites fiveSharp lastIsEntry Bridge.quietRange "
       "Bridge.lastRange Bridge.maximum sixteenMass sixteenWord familySites "
       "familyEight unboundedEight familyCount exactlyFour noUniformEight "
       "Bridge.uniform longStandard everyMass Bridge.allMax Global.decreases localCertificate").split()


def closure():
    done, stack, result = set(),set(),[]

    def visit(name):
        if name in done or name == "Std":
            return
        if name in stack:
            raise ValueError("Circular dependency at "+name)
        paths = [base/(name+".lean") for base in SOURCES if (base/(name+".lean")).is_file()]
        if len(paths) != 1:
            raise ValueError(f"Expected one source for {name}, found {paths}")
        file, = paths
        stack.add(name)
        for line in file.read_text(encoding="utf-8").splitlines():
            if line.startswith("import "):
                match = re.fullmatch(r"import ([A-Za-z][A-Za-z0-9_]*)",line.strip())
                if not match:
                    raise ValueError("Review import format in "+str(file))
                visit(match[1])
        stack.remove(name)
        done.add(name)
        result.append(file)

    visit("MainNine")
    return result


def prepare(file, target, original):
    code = file.read_text(encoding="utf-8")
    if file.stem == "Standard":
        if code.count(NATIVE) != 1:
            raise ValueError("Review Standard.lean before proceeding.")
        if original:
            shutil.copyfile(file,target)
            code = code.replace(NATIVE,"")
        else:
            code = code.replace(NATIVE,KERNEL)
            target.write_text(code,encoding="utf-8",newline="\n")
    else:
        shutil.copyfile(file,target)
    forbidden = r"\b(axiom|sorry|admit|native_decide|unsafe|sorryAx|ofReduceBool|trustCompiler)\b"
    if re.search(forbidden,code):
        raise ValueError("Unexpected proof mechanism in "+str(file))


def audit(report):
    observed = {}
    for line in report.splitlines():
        result = re.fullmatch(r"'([^']+)' depends on axioms: \[([^\]]*)\]",line)
        if result:
            name, names = result.groups()
            deps = set(names.split(", "))
        else:
            result = re.fullmatch(r"'([^']+)' does not depend on any axioms",line)
            if not result:
                continue
            name, = result.groups()
            deps = set()
        if deps - STANDARD:
            raise RuntimeError("Unexpected proof dependency: "+line)
        # Boundary and MainGuard both report this same imported theorem.
        if name in observed and (name != "Langton.Guard.sharpForward" or
                                 observed[name] != deps):
            raise RuntimeError("Unexpected duplicate proof report: "+line)
        observed[name] = deps
    for label in MAIN+AUX:
        key = "Langton.Nine."+label
        if key not in observed:
            raise RuntimeError("Missing proof audit for "+key)
    for label in MAIN:
        if observed["Langton.Nine."+label] != STANDARD:
            raise RuntimeError("Review changed main dependencies: "+label)
    for label in ["seedNodes","validNodes","checkE","checkFour"]:
        if observed["Langton.Nine."+label] != {"propext"}:
            raise RuntimeError("Review changed finite checks: "+label)
    if observed["Langton.Nine.allReturns"]:
        raise RuntimeError("The return tree should be axiom-free.")
    return len(observed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list",action="store_true")
    parser.add_argument("--lean",default="lean")
    parser.add_argument("--tmp-root",type=Path)
    parser.add_argument("--log",type=Path)
    parser.add_argument("--timings",type=Path,help="optional tab-separated timing log")
    parser.add_argument("--original-standard",action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay",action="store_true",help="fresh Lean environment")
    mode.add_argument("--replay-each",action="store_true",
                      help="replay project modules in separate processes")
    parser.add_argument("--memory",type=int,default=2400,
                        help="Lean -M setting for a single source module")
    opt = parser.parse_args()
    files = closure()
    if opt.list:
        for f in files:
            print(hashlib.sha256(f.read_bytes()).hexdigest(),f.relative_to(PROJECT).as_posix())
        return
    path = shutil.which(opt.lean)
    if not path:
        raise FileNotFoundError("Use --lean to specify Lean 4.30.0")
    lean = Path(path).absolute()
    log, timing = [],["target\tseconds"]

    def emit(line):
        print(line,flush=True)
        log.append(line)

    with tempfile.TemporaryDirectory(prefix="langton-nine-",dir=opt.tmp_root) as tmp:
        work = Path(tmp).resolve()
        env = {**os.environ,"LEAN_PATH":str(work),"LEAN_NUM_THREADS":"1"}
        env.pop("LEAN_SRC_PATH",None)
        env["PATH"] = str(lean.parent)+os.pathsep+env.get("PATH","")

        def run(name, binary, *args):
            start = time.monotonic()
            result = subprocess.run([str(binary),*args],cwd=work,env=env,
                                    stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                    text=True,encoding="utf-8",errors="replace")
            timing.append(f"{name}\t{time.monotonic()-start:.2f}")
            if opt.timings:
                opt.timings.write_text("\n".join(timing)+"\n",encoding="utf-8",newline="\n")
            out = result.stdout.strip()
            if out:
                emit(out)
            result.check_returncode()
            if any(x in out for x in ("warning:","error:","sorryAx","Lean.ofReduceBool",
                                      "Lean.trustCompiler")):
                raise RuntimeError("Unexpected diagnostics or dependencies in "+name)
            return out

        if "version 4.30.0," not in run("version",lean,"--version"):
            raise RuntimeError("The audit is pinned to Lean 4.30.0.")
        emit(f"Clean source build of MainNine and imports, {len(files)} project modules, workers=1")
        emit("Standard.lean: "+("unaltered source" if opt.original_standard else
             "temporary dictionary_size proof uses kernel decide"))
        for f in files:
            prepare(f,work/f.name,opt.original_standard)
            emit("Building "+f.stem)
            run(f.stem,lean,"-j1",f"-M{opt.memory}","-o",f.stem+".olean",f.name)
        count = audit("\n".join(log))
        emit(f"Kernel compilation verified. Audited {count} distinct declarations, "
             f"including {len(MAIN)+len(AUX)} required Nine reports.")
        if opt.replay or opt.replay_each:
            checker = lean.with_name("leanchecker"+lean.suffix)
            if not checker.is_file():
                prefix = subprocess.check_output([str(lean),"--print-prefix"],env=env,
                                                 text=True,encoding="utf-8").strip()
                checker = Path(prefix)/"bin"/("leanchecker"+lean.suffix)
            if not checker.is_file():
                raise FileNotFoundError("Could not locate leanchecker in the Lean distribution.")
        if opt.replay_each:
            emit("Replaying each project module from its imports in a separate process")
            for f in files:
                replay = run("replay-"+f.stem,checker,"-v",f.stem)
                if ("replaying "+f.stem) not in replay.splitlines():
                    raise RuntimeError("Missing module replay for "+f.stem)
        if opt.replay:
            emit("Replaying MainNine and its entire import closure in a fresh environment")
            replay = run("replay",checker,"--fresh","-v","MainNine")
            if "replaying MainNine with --fresh" not in replay:
                raise RuntimeError("No confirmation of the fresh replay.")
    emit("PASS. MainNine checked with only standard Lean axioms.")
    if opt.log:
        opt.log.write_text("\n".join(log)+"\n",encoding="utf-8",newline="\n")


if __name__ == "__main__":
    main()
