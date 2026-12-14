"""Five sharp budget switches on the union of the three domains.

Use --mode sample to verify the row counterexample and catalogue size.
Use --mode proofs for the mathematical reduction. Use --mode all to
include the four square campaigns and two complementary campaigns.
A single batch can be run independently with --part NAME.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import radius_check as rp

check, PRE, END = rp.check, rp.PRE, rp.END
ADDED = {
    "RadiusExtraDirect": (256, "near"),
    "RadiusExtraFront": (1024, "rays"),
}
RUNS = {**rp.RUNS, **ADDED}
NATIVE = {*rp.NATIVE, *ADDED, "ExtraData"}
MODES = {
    "sample": ("ExtraData",),
    "proofs": ("ExtraRow", "ExtraData"),
    "all": ("MainExtension",),
}


def kernels_for(mode, part):
    if part:
        if part.split("Part")[0] in rp.RUNS:
            return rp.kernels_for(mode, part)
        return (*rp.BASE, *rp.EXTRA, "ExtraKernel")
    base = rp.KERNELS if mode == "all" else rp.KERNELS[:-1]
    return (*base, "ExtraKernel", "ExtraRowKernel")


def local_files(aux):
    rp.local_files(aux)
    for path in HERE.glob("*.lean"):
        shutil.copyfile(path, aux / path.name)
    return []


def generate_group(name):
    if name in rp.RUNS:
        return rp.generate_group(name)
    size, pred = ADDED[name]
    return lambda aux: rp.partition(aux, name, "Radius.Extension.extras",
        "Radius.Extension."+pred, 9910, size, "ExtraKernel")


def generate(work, mode, part=None):
    roots = [part] if part else list(MODES[mode])
    gens = {"Local": local_files, **{k: generate_group(k) for k in RUNS}}
    kernels = kernels_for(mode, part)
    order, groups = check.materialize(work, [*kernels, *roots], gens, NATIVE, part)
    required = []
    if part:
        required = [part+"_ok"]
    else:
        for name in order:
            path = work / (name+".lean")
            if name in RUNS:
                required.append(name+"_ok")
            elif ((HERE / path.name).is_file() or (HERE.parent / path.name).is_file()
                  or name == "ExCostTicksData"):
                required += rp.module_theorems(path)
        if "RadiusPartition" in order:
            required += ["Sensor.pump","Sensor.pumpRight"]
    if len(set(required)) != len(required):
        raise ValueError("Duplicate declaration in the extension audit.")
    check.print_axioms(work, roots, required)
    return order, groups, required


def expected(groups):
    table = rp.expected(groups)
    for group in ADDED:
        units = [group, *groups[group]]
        table[group+"_ok"] = {PRE+n+"_ok"+END for n in units}
        for member in groups[group]:
            table[member+"_ok"] = {PRE+member+"_ok"+END}

    def add(keys, values):
        for key in keys.split():
            table["Radius.Extension."+key] = values

    old = rp.SHORT | rp.DEEP
    square = table["Radius.Plus.certified"]
    panel = square | table["RadiusExtraDirect_ok"] | table["RadiusExtraFront_ok"]
    data = {PRE+"Radius.Extension.data_ok"+END}
    add("data_ok row_count", data)
    add("size_ok", {PRE+"Radius.Extension.size_ok"+END})
    add("Coverage.every Coverage.upper Coverage.tail Coverage.predecessor Coverage.threshold row_improves", old)
    add("checked", panel)
    add("every budget_tail predecessor budget_threshold", panel | old)
    add("beats_square", square | old | data)
    return table


def audit(report, required, groups):
    parsed, native = check.read_axioms(report, required)
    if set(parsed) != {PRE+n for n in required}:
        raise ValueError("Unexpected declarations in the extension audit.")
    want = expected(groups)
    for key in required:
        got = parsed[PRE+key] - check.STANDARD
        allowed = want.get(key, set())
        if got != allowed:
            raise ValueError(f"Bad dependencies in {key}: extra {got-allowed}, missing {allowed-got}")
    return native


class Builder(rp.Builder):
    audit = staticmethod(audit)
    native_modules = NATIVE

    def __init__(self, work, options):
        super().__init__(work, options)
        self.kernels = kernels_for(options.mode, options.part)

    def build(self, order, groups):
        bypart = {unit:key for key in RUNS for unit in groups[key]}
        done = set()
        for name in order:
            if name in done:
                continue
            if name in bypart and not self.opts.part:
                key = bypart[name]
                units = groups[key]
                self.message(f"Starting {len(units)} independent {key} checks")
                with ThreadPoolExecutor(self.opts.jobs) as pool:
                    list(pool.map(self.compile,units))
                done.update(units)
            else:
                self.compile(name)
                done.add(name)
                if name == self.kernels[-1] and not self.kernel:
                    self.link()
        if done != set(order):
            raise ValueError("Incomplete module list in extension proof.")


if __name__ == "__main__":
    check.main(MODES,generate,Builder,__doc__)
