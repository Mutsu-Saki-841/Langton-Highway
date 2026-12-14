"""Compile and audit the conditional entry theorem from source.

By default the temporary copy of Standard.lean uses kernel decide in place
of its one unused native decision.  Use --original-standard for byte-identical
sources.  Both builds must verify the same final theorem dependencies.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
MODULES = [
    (HERE.parents[1] / "formal", "Ant Standard ReplayWindows"),
    (HERE.parent / "lean", "GuardData Guard Collision Forcing Tracks Axis Boundary MainGuard"),
    (HERE.parent / "lean13", "Branches13 Conflict13 Finite13 Period13 Sharp13 Main13"),
    (HERE, "EntryBasic EntryFrame EntryTerminal EntryHigh EntryRoots EntryCheck EntryAudit "
           "EntryBack EntryBound EntryUnique EntryPlay EntryStrip EntrySeed EntryExact "
           "EntryWindows MainEntry"),
]
ROOTS = ("extend upper conditionalUpper uniqueTape stripRun seedPattern attained "
         "quietMid quietTailMid quietTailLong lastMid lastLong seedFeasible feasibleIff "
         "atMaximum exactMaximum uniqueMaximum parity peakWords").split()
TREE_ROOTS = ("treeZ", "treeA", "treeD", "treeSizes", "mask9Check")
NATIVE_LINE = "theorem dictionary_size : dictionary.eraseDups.length = 84 := by native_decide"
KERNEL_LINE = "set_option maxHeartbeats 50000000 in\n" + NATIVE_LINE.replace("native_decide", "decide")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lean", default="lean")
    p.add_argument("--log", type=Path)
    p.add_argument("--tmp-root", type=Path)
    p.add_argument("--original-standard", action="store_true")
    p.add_argument("--replay", action="store_true",
                   help="also run leanchecker --fresh on the final import closure")
    args = p.parse_args()
    location = shutil.which(args.lean)
    if not location:
        raise FileNotFoundError("Use --lean to specify the Lean 4.30.0 executable")
    lean = Path(location).resolve()
    log = []

    def emit(line):
        print(line, flush=True)
        log.append(line)

    with tempfile.TemporaryDirectory(prefix="langton-entry-", dir=args.tmp_root) as tmp:
        work = Path(tmp).resolve()
        env = {**os.environ, "LEAN_PATH": str(work), "LEAN_NUM_THREADS": "1"}
        env["PATH"] = str(lean.parent) + os.pathsep + env.get("PATH", "")
        env.pop("LEAN_SRC_PATH", None)

        def run(*cmd, binary=lean):
            result = subprocess.run([str(binary), *cmd], cwd=work, env=env, text=True,
                                    encoding="utf-8", errors="replace",
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            out = result.stdout.strip()
            if out:
                emit(out)
            result.check_returncode()
            if any(t in out for t in ("warning:", "error:", "sorryAx", "Lean.ofReduceBool",
                                      "Lean.trustCompiler")):
                raise RuntimeError("Unexpected diagnostics or proof dependencies")
            return out

        if "version 4.30.0," not in run("--version"):
            raise RuntimeError("This audit uses Lean 4.30.0")
        emit("Fresh source-only build, workers=1")
        emit("Standard.lean: " + ("unaltered source" if args.original_standard else
                                 "temporary dictionary_size proof uses kernel decide"))
        for folder, names in MODULES:
            for name in names.split():
                file = name + ".lean"
                original = folder / file
                code = original.read_text(encoding="utf-8")
                permitted = name == "Standard" and args.original_standard
                if name == "Standard" and not permitted:
                    if code.count(NATIVE_LINE) != 1:
                        raise ValueError("Review the changed Standard.lean first")
                    code = code.replace(NATIVE_LINE, KERNEL_LINE)
                    (work / file).write_text(code, encoding="utf-8", newline="\n")
                else:
                    shutil.copyfile(original, work / file)
                inspect = code.replace(NATIVE_LINE, "") if permitted else code
                if re.search(r"\b(unsafe|axiom|sorry|admit|native_decide|sorryAx)\b", inspect):
                    raise ValueError("Unexpected proof shortcut in " + file)
                emit("Building " + name)
                run("-j1", "-M1400", "-o", name+".olean", file)
        if args.replay:
            checker = lean.with_name("leanchecker"+lean.suffix)
            if not checker.is_file():
                raise FileNotFoundError("Cannot locate leanchecker next to lean")
            emit("Replaying MainEntry including all imports in a fresh environment")
            result = run("--fresh", "-v", "MainEntry", binary=checker)
            if "replaying MainEntry with --fresh" not in result:
                raise RuntimeError("Missing leanchecker replay confirmation")
    report = "\n".join(log)
    expected = {label: "propext, Classical.choice, Quot.sound" for label in ROOTS}
    expected.update({label: "propext" for label in TREE_ROOTS})
    expected["seedData"] = "propext, Quot.sound"
    for label, axioms in expected.items():
        line = f"'Langton.Entry.{label}' depends on axioms: [{axioms}]"
        if report.splitlines().count(line) != 1:
            raise RuntimeError("Unexpected proof dependencies for " + label)
    emit(f"PASS. {len(expected)} Entry results audited. "
         "Tree, size and mask checks use propext alone.")
    if args.log:
        args.log.write_text("\n".join(log)+"\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
