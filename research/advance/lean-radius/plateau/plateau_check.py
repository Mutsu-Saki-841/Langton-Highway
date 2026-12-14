"""Natural cost blocks, time plateaus and window plateaus with Lean 4.30.0.

Use --mode sample for the five-column cost audit, --mode proofs for
the conditional arguments, --mode all for the closed results or
--part NAME for an independent batch.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import radius_check as rp
import joint_check as jc

check, PRE, END = rp.check, rp.PRE, rp.END
ADDED = {"RadiusPlateau": (1024, "Joint.Early.rays", "PlatformKernel")}
RUNS = {**rp.RUNS, **ADDED}
NATIVE = {*jc.NATIVE, *ADDED, "PlatformData"}
KERNELS = (*rp.KERNELS, "JointRayKernel", "JointExampleKernel", "JointCurvesKernel",
           "PlatformKernel", "PlatformPricesKernel")
MODES = {
    "sample": ("PlatformData",),
    "proofs": ("PlatformBudget", "PlatformClock", "PlatformFits", "PlatformData",
               "JointData", "JointCurvesData"),
    "all": ("MainJointPlateau",),
}


def kernels_for(mode, part):
    if part:
        if part.split("Part")[0] in rp.RUNS:
            return rp.kernels_for(mode, part)
        return (*rp.BASE, "JointRayKernel", "PlatformKernel")
    if mode == "sample":
        return (*rp.LAWS, "PlatformPricesKernel")
    return KERNELS


def local_files(aux):
    rp.local_files(aux)
    for path in HERE.glob("*.lean"):
        shutil.copyfile(path, aux / path.name)
    return []


def generate_group(name):
    size, pred, dep = RUNS[name]
    return lambda aux: rp.partition(aux, name, "Radius.shapes4", "Radius."+pred, 57856, size, dep)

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
        raise ValueError("Duplicate declaration in the plateau audit.")
    check.print_axioms(work, roots, required)
    return order, groups, required


def expected(groups):
    table = jc.expected({**{k:[] for k in jc.RUNS}, **groups})
    for group in ADDED:
        units = [group, *groups[group]]
        table[group+"_ok"] = {PRE+n+"_ok"+END for n in units}
        for member in groups[group]:
            table[member+"_ok"] = {PRE+member+"_ok"+END}

    def add(keys, values):
        for key in keys.split():
            table["Radius.Joint.Platform."+key] = values

    old = rp.SHORT | rp.DEEP
    motif = {"Langton.Motif.checked"+END+"✝"}
    price = {PRE+"Radius.Joint.Platform.prices_ok"+END}
    add("prices_ok prices", price)
    add("""Checks.under Checks.physical_time Checks.occurs Checks.clock_order Checks.time_values
        Checks.time_list Checks.comparison Checks.window Checks.six_time Checks.six_time_at
        Checks.time_rivals Checks.time_left Checks.time_right Checks.time_small Checks.clock
        Checks.previous""", old)
    add("""Checks.over deep_choice lift_deep below_deep Checks.costly Checks.fifth
        deep_cost placed deep_time charge deep_window""", rp.DEEP)
    add("""Checks.budget Fits.reach Checks.full_values Checks.full_winners Checks.realized
        Checks.indexed Checks.wide Checks.reach Checks.enough Checks.values Checks.maxima
        Checks.winners Checks.three Checks.on_shelf Checks.shelf Checks.width""", old | motif)
    add("lift_short Checks.stop Checks.medium short_cost short_hit Checks.rapid", rp.SHORT | motif)
    add("short_bill", rp.SHORT)
    base = table["Radius.evidence"] | table["RadiusPlateau_ok"]
    for term in ("witnesses_ok", "shortProfiles_ok", "Curves.tails_ok", "Curves.fees_ok"):
        base |= table["Radius.Joint."+term]
    add("checked", base)
    add("clock_exact clock_winners clock_beyond previous time_values time_winners", base | old)
    add("triple segment placements required_width required_cost", base | old | motif)
    add("window_values window_winners", base | old | motif | price | table["Radius.Plus.certified"])
    return table


def audit(report, required, groups):
    parsed, native = check.read_axioms(report, required)
    if set(parsed) != {PRE+n for n in required}:
        raise ValueError("Unexpected declarations in the plateau audit.")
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
            raise ValueError("Incomplete module list in plateau proof.")


if __name__ == "__main__":
    check.main(MODES,generate,Builder,__doc__)
