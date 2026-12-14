"""All short-window costs, complete optimizer sets at widths 6 to 10,
and the sharp endpoint rectangles. Lean 4.30.0 and Python 3.10+.

The sample validates every supplied card, both obstructions and the
radius-compression checks. Proofs verifies the conditional reductions.
Use --mode all for closed results or --part NAME for a single batch.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "plateau"))
import plateau_check as pc
import radius_check as rp
import cards

check, PRE, END = rp.check, rp.PRE, rp.END
CARD_SOURCE = HERE / "cards.csv"
ADDED = {
    "RadiusCards": (256, "Joint.Corner.directTest", "CornerTable"),
    "RadiusPort": (1024, "Joint.Corner.rayTest", "CornerTable"),
}
RUNS = {**pc.RUNS, **ADDED}
NATIVE = {*pc.NATIVE, *ADDED, "CornerChecks"}
EXTRA = ("CornerKernel", "CornerProbe", "CornerTable")
MODES = {
    "sample": ("CornerChecks",),
    "proofs": (*pc.MODES["proofs"], "CornerSharp", "CornerMinimum", "CornerChecks"),
    "all": ("MainJointCorners",),
}


def kernels_for(mode, part):
    if part and part.split("Part")[0] in pc.RUNS:
        return pc.kernels_for(mode, part)
    if part or mode == "sample":
        return (*rp.BASE, *rp.EXTRA, *EXTRA)
    return (*pc.KERNELS, *EXTRA)


def local_files(aux):
    pc.local_files(aux)
    cards.generate(CARD_SOURCE, aux)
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
                  or (pc.HERE / path.name).is_file() or name == "ExCostTicksData"):
                required += rp.module_theorems(path)
        if "RadiusPartition" in order:
            required += ["Sensor.pump","Sensor.pumpRight"]
    if len(set(required)) != len(required):
        raise ValueError("Duplicate declaration in the corner audit.")
    check.print_axioms(work, roots, required)
    return order, groups, required



def expected(groups):
    table = pc.expected(groups)
    for group in ADDED:
        units = [group, *groups[group]]
        table[group+"_ok"] = {PRE+n+"_ok"+END for n in units}
        for member in groups[group]:
            table[member+"_ok"] = {PRE+member+"_ok"+END}

    def add(keys, values):
        for key in keys.split():
            table["Radius.Joint.Corner."+key] = values

    old = rp.SHORT | rp.DEEP
    motif = {"Langton.Motif.checked"+END+"✝"}
    add("raw_short", rp.SHORT | motif)
    add("before_cost Complete.cheap_loss", old)
    add("""Complete.six_cap Complete.five_cap Complete.boundary Complete.radius_loss
        Complete.six_loss Complete.five_loss Complete.captures Complete.recovers
        Saved.jump Saved.threshold Backed.named Facts.cover Facts.real Facts.dominate
        Facts.values Facts.winners Saved.simple Complete.six_values Complete.six_all
        Complete.five_values Complete.five_all Complete.approach Complete.accurate
        Complete.recovered""", old | motif)
    tests = set()
    for name in ("cards_ok","limits_ok","white_ok","samples_ok","shadow_ok"):
        unit = {PRE+"Radius.Joint.Corner."+name+END}
        add(name,unit)
        if name!="shadow_ok":
            tests |= unit
    root = table["Radius.Joint.Platform.checked"] | table["Radius.Joint.Platform.prices"]
    full = root | tests | table["RadiusCards_ok"] | table["RadiusPort_ok"]
    saved = full | table["Radius.Joint.Corner.shadow_ok"]
    add("complete", full)
    add("saved", saved)
    add("optima", table["Radius.Joint.optima"])
    add("values winners endpoint_values endpoint_winners tie value_rectangles all_rectangles",
        full | old | motif)
    add("compressed minimal boundary_prices", saved | old | motif)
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
            raise ValueError("Incomplete module list in corner proof.")


if __name__ == "__main__":
    check.main(MODES,generate,Builder,__doc__)
