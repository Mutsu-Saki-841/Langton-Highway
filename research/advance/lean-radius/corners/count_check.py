"""Sharp multiplicities of the two-parameter short-window optimization.
Use --mode all to prove the peak sizes, their complete budget-radius
regions and every maximizing pair on these regions. The sample checks
the numerical hypotheses for the multiplicity estimates.
"""
from __future__ import annotations

import corners_check as co

rp, pc, check = co.rp, co.pc, co.check
HERE, PRE, END, RUNS = co.HERE, co.PRE, co.END, co.RUNS
NATIVE = {*co.NATIVE, "CountData"}
MODES = {
    "sample": ("CountData",),
    "proofs": (*co.MODES["proofs"], "CountCrown", "CountData"),
    "all": ("MainJointCounts",),
}


def kernels_for(mode, part):
    if part:
        return co.kernels_for(mode, part)
    return (*co.kernels_for(mode, None), "CountMass")


def generate(work, mode, part=None):
    roots = [part] if part else list(MODES[mode])
    gens = {"Local": co.local_files, **{k: co.generate_group(k) for k in RUNS}}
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
                  or (pc.HERE / path.name).is_file() or name == "ExCostTicksData"):
                required += rp.module_theorems(path)
        if "RadiusPartition" in order:
            required += ["Sensor.pump","Sensor.pumpRight"]
    if len(set(required)) != len(required):
        raise ValueError("Duplicate declaration in the corner audit.")
    check.print_axioms(work, roots, required)
    return order, groups, required



def expected(groups):
    table = co.expected(groups)
    prefix = "Radius.Joint.Corner.Ties."

    def add(keys, values):
        for key in keys.split():
            table[prefix+key] = values

    inherited = table["Radius.Joint.Corner.Facts.winners"]
    add("""Limits.upper Limits.tight Limits.line_member Limits.hits Limits.arrangement
        Limits.fits Limits.all_seats Limits.capacity_bound Limits.recorded Limits.big
        Limits.at_least Limits.ceiling Limits.record_cases Limits.attain""", inherited)
    total = table["Radius.Joint.Corner.complete"].copy()
    for name in ("mass_ok", "lines_ok", "exits_ok"):
        unit = {PRE+prefix+name+END}
        add(name, unit)
        total |= unit
    add("limits", total)
    add("ceiling attain record_cases winners", total | inherited)
    return table


def audit(report, required, groups):
    parsed, native = check.read_axioms(report, required)
    if set(parsed) != {PRE+n for n in required}:
        raise ValueError("Unexpected declarations in the corner audit.")
    want = expected(groups)
    for key in required:
        got = parsed[PRE+key] - check.STANDARD
        allowed = want.get(key, set())
        if got != allowed:
            raise ValueError(f"Bad dependencies in {key}: extra {got-allowed}, missing {allowed-got}")
    return native


class Builder(co.Builder):
    audit = staticmethod(audit)
    native_modules = NATIVE

    def __init__(self, work, options):
        super().__init__(work, options)
        self.kernels = kernels_for(options.mode, options.part)

if __name__ == "__main__":
    check.main(MODES,generate,Builder,__doc__)
