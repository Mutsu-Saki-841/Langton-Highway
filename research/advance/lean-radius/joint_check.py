"""Joint budget-radius checks, Lean 4.30.0.

This extends radius_check.py without modifying its source closure. The
sample verifies the short-family and ordinary witness curves. The bounds
mode uses six exhaustive groups, all uses eight. The proofs mode checks
the original conditional theorems without exhaustive placement computation.
The intervals mode replays only the additional pure arithmetic.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import radius_check as rp

check, cost_check = rp.check, rp.cost_check
HERE, PRE, END = rp.HERE, rp.PRE, rp.END
ADDED = {
    "RadiusCeiling": (256, "Joint.near", "JointNearKernel"),
    "RadiusMultiplicity": (1024, "Joint.rays", "JointRayKernel"),
    "RadiusFive": (1024, "Joint.Thin.rays", "JointThinKernel"),
    "RadiusClock": (256, "Joint.Clock.near", "JointClockKernel"),
}
RUNS = {**rp.RUNS, **ADDED}
KERNELS = ("JointNearKernel", "JointRayKernel", "JointExampleKernel",
           "JointCurvesKernel", "JointThinKernel", "JointClockKernel")
DATA = ("JointData", "JointCurvesData", "JointClockData", "ExCostExamples")
MODES = {
    "intervals": ("JointAllLists",),
    "kernel": (*rp.MODES["kernel"], "JointMeter", "JointNear"),
    "sample": DATA,
    "proofs": ("PlusWitness", "JointClockLower", "JointRates", *DATA),
    "bounds": ("MainJointBounds",),
    "all": ("MainJointBand",),
}
NATIVE = {*rp.NATIVE, *ADDED, *DATA}


def kernels_for(mode, part):
    if part:
        key = part.split("Part")[0]
        if key in rp.RUNS:
            return rp.kernels_for(mode, part)
        if key == "RadiusFive":
            return (*rp.BASE, "JointRayKernel", "JointThinKernel")
        return (*rp.BASE, ADDED[key][-1])
    if mode == "intervals":
        return ()
    if mode == "sample":
        return (*rp.LAWS, *[q for q in KERNELS if q not in ("JointNearKernel","JointThinKernel")])
    return (*rp.KERNELS, *KERNELS)


def generate_group(name):
    size, pred, dep = RUNS[name]
    return lambda aux: rp.partition(aux, name, "Radius.shapes4", "Radius."+pred, 57856, size, dep)


def generate(work, mode, part=None):
    roots = [part] if part else list(MODES[mode])
    gens = {"Local": rp.local_files, **{k: generate_group(k) for k in RUNS}}
    kernels = kernels_for(mode, part)
    order, groups = check.materialize(work, [*kernels, *roots], gens, NATIVE, part,
        cost_check.projected if mode == "kernel" and not part else None)
    required = []
    if part:
        required = [part+"_ok"]
    else:
        for name in order:
            path = work / (name+".lean")
            if name in RUNS:
                required.append(name+"_ok")
            elif (HERE / path.name).is_file() or name in ("ExCostExamples","ExCostTicksData"):
                required += rp.module_theorems(path)
        if "RadiusPartition" in order:
            required += ["Sensor.pump","Sensor.pumpRight"]
    if len(set(required)) != len(required):
        raise ValueError("Duplicate declaration in the joint audit.")
    check.print_axioms(work, roots, required)
    return order, groups, required


def expected(groups):
    """Complete allowlist. Unlisted declarations may use only standard Lean axioms."""
    table = rp.expected(groups)
    for group in ADDED:
        units = [group,*groups[group]]
        table[group+"_ok"] = {PRE+n+"_ok"+END for n in units}
        for member in groups[group]:
            table[member+"_ok"] = {PRE+member+"_ok"+END}
    for mod in DATA:
        root = check.HERE if mod == "ExCostExamples" else HERE
        for key in rp.module_theorems(root / (mod+".lean")):
            table[key] = {PRE+key+END}

    def add(keys, values):
        for key in keys.split():
            table["Radius.Joint."+key] = values

    old = rp.SHORT | rp.DEEP
    motif = {"Langton.Motif.checked"+END+"✝"}
    add("short_strict short_selection short_choice Clock.quick quick_value Profile.long Profile.bounds",
        rp.SHORT)
    add("deep_value deep_strict long_choice Clock.deep deep_hit lower_offer", rp.DEEP)
    add("""opt_exists Detailed.compare Clock.Verified.exception Clock.Verified.pointwise
        Clock.Verified.upper Clock.Verified.unique Clock.Verified.sharp Tests.lower_cases
        Tests.lower Tests.short_offer Tests.short_lower Tests.ordinary_offer Tests.delay_lower
        Tests.medium Tests.coord Clock.Verified.coord Tests.optimal Clock.Verified.optimal
        Tests.physical Tests.unbounded Tests.delay_cap Tests.stabilizes Tests.stable_opt
        Tests.times Tests.time_lower pay_upper Tests.exception Tests.attain Tests.pointwise
        Tests.upper Tests.unique""", old)
    add("Detailed.quick_hit Detailed.necessary", rp.SHORT | motif)
    add("""Clock.equality Clock.on_grid Clock.first Clock.sharp Detailed.on_grid Detailed.equality
        Detailed.first Detailed.minimum Detailed.sharp Detailed.first_tie Detailed.second_tie""",
        old | motif)

    scope = table["Radius.Plus.extended"] | table["RadiusCeiling_ok"] | table["RadiusMultiplicity_ok"]
    core = scope | table["Radius.Plus.limits"] | table["Radius.Plus.families_ok"] | table["Cost.hot_ok"]
    for term in ("cheap_ok","witnesses_ok","shortProfiles_ok"):
        core |= table["Radius.Joint."+term]
    detail = core | table["RadiusFive_ok"] | table["Radius.Joint.Curves.tails_ok"] \
             | table["Radius.Joint.Curves.fees_ok"]
    time = core | table["RadiusClock_ok"] | table["Radius.Joint.Clock.disks_ok"]
    add("scope",scope)
    add("tests",core)
    add("detailed",detail)
    add("verified",time)
    add("optima",table["Radius.evidence"] | table["Radius.Joint.cheap_ok"] | old)
    add("bounds upper_winner sharp_upper time_optima settled settled_max rate_optimal growing realized",
        core | old)
    add("""lower_equality lower_winners first_lower lower_family sharp_lower ordinary_tie short_tie
        delay_lower_winners delay_first delay_lower""", detail | old | motif)
    add("delay_upper_winner delay_upper rate_time",time | old)
    add("delay_law",time | detail | old | motif)
    add("""Detailed.delay_interval Detailed.delay_only Detailed.interval Detailed.at_interval
        Detailed.sharing Detailed.start Detailed.last_pair""", old | motif)
    add("""delay_interval delay_only lower_interval tie_rule tie_start ordinary_series short_series
        ordinary_minimum short_minimum short_radius_example paired never_triple ordinary_windows short_windows all_windows""",detail | old | motif)
    return table


def audit(report, required, groups):
    parsed, native = check.read_axioms(report, required)
    if set(parsed) != {PRE+n for n in required}:
        raise ValueError("Unexpected declarations in the joint audit.")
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
                if self.kernels and name == self.kernels[-1] and not self.kernel:
                    self.link()
        if done != set(order):
            raise ValueError("Incomplete module list in joint proof.")


if __name__ == "__main__":
    check.main(MODES,generate,Builder,__doc__)
