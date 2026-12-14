"""Rebuild the sharp radius and budget theorems with Lean 4.30.0.

The default sample checks the positive examples and finite price proposals.
Use --mode kernel for the standalone machine proofs, --mode proofs for all
implications and witnesses, --mode radius for the first exhaustive campaign,
or --mode all for the complete closed results.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lean-exclusion"))
import check
import cost_check
from parts import partition
import machines

BASE = (*cost_check.KERNELS, "RadiusNearKernel", "RadiusRayKernel")
LAWS = (*BASE, "RadiusDriver", "RadiusFactorKernel", "RadiusLawKernel")
EXTRA = ("PlusMenu", "PlusKernel")
KERNELS = (*LAWS, *EXTRA, "PlusBins", "PlusExamples")
MODES = {
    "kernel": ("RadiusOrdinary", "RadiusPartition", "PlusRapid", "ExCostClock"),
    "sample": ("RadiusData", "PlusData", "ExCostTicksData"),
    "proofs": ("PlusWitness",),
    "radius": ("MainRadius",),
    "all": ("MainRadiusPlus",),
}
RUNS = {
    "RadiusNear": (256, "near", "RadiusNearKernel"),
    "RadiusRays": (1024, "rays", "RadiusRayKernel"),
    "RadiusFast": (256, "Plus.near", "PlusKernel"),
    "RadiusLimits": (1024, "Plus.rays", "PlusKernel"),
}
NATIVE = {"RadiusData", "PlusData", "ExCostTicksData", *RUNS}


def kernels_for(mode, part):
    if part:
        key = part.split("Part")[0]
        if key == "RadiusNear":
            return BASE[:-1]
        if key == "RadiusRays":
            return BASE
        return (*BASE, *EXTRA)
    return LAWS if mode == "radius" else KERNELS


def local_files(aux):
    machines.generate(check.FORMAL, aux)
    for path in HERE.glob("*.lean"):
        shutil.copyfile(path, aux / path.name)
    return []


def generate_group(key):
    size, pred, dep = RUNS[key]
    return lambda p: partition(p, key, "Radius.shapes4", "Radius."+pred, 57856, size, dep)


def module_theorems(path):
    text = path.read_text(encoding="utf8")
    namespace, = re.findall(r"^namespace Langton\.Exclusion\.(\S+)", text, re.M)
    return [namespace+"."+n for n in re.findall(r"^theorem (\S+)\s", text, re.M)]


def generate(work, mode, part=None):
    roots = [part] if part else list(MODES[mode])
    gens = {"Local": local_files, **{name: generate_group(name) for name in RUNS}}
    kernels = kernels_for(mode, part)
    order, groups = check.materialize(work, [*kernels, *roots], gens, NATIVE, part,
        cost_check.projected if mode == "kernel" and not part else None)
    if part:
        required = [part+"_ok"]
    else:
        required = []
        for name in order:
            if name in RUNS:
                required.append(name+"_ok")
            elif (HERE / (name+".lean")).is_file():
                required += module_theorems(work / (name+".lean"))
        if "ExCostTicksData" in order:
            required.extend("Cost."+n for n in
                "schedule_ok shallow_ok failure_time_ok jump_ok early_ok".split())
        if "RadiusPartition" in order:
            required.extend(["Sensor.pump","Sensor.pumpRight"])
    if len(set(required)) != len(required):
        raise ValueError("Duplicate declaration in the audit.")
    check.print_axioms(work, roots, required)
    return order, groups, required


# Public Lean declarations in the release that depend on the compiled
# witnesses. All other inherited declarations must be compiler independent.
END = "._native.native_decide.ax_1_1"
PRE = "Langton.Exclusion."
DEEP = {"Langton.Deep."+n+END for n in ("certified", "certified7", "cost_7")}
DEEP.add("Langton.Deep.checked"+END+"✝")
SHORT = {"Langton.Tail."+n+END for n in
         "intro_bad intro_bits intro_fee intro_stays one_tile stays tile_cost tile_reads".split()}
SHORT.update({"Langton.replay1176_run"+END, "Langton.Short.checked"+END+"✝",
              "Langton.Tail.one_tile._native.native_decide.ax_1_2"})
FROM_DEEP = set("""Plus.deep_below Plus.deep_upper first_part last_part Ordinary.behind deep_behind
  Law.top_positive Law.deep_wide Law.deep_less Law.price_exact Law.price_mono Law.saturation
  champion_first Law.LongChecked.champion_count at_863 beats_at_863 deep_formula top_formula
  top_saturates beats_at_1644""".split())
FROM_SHORT = set("""Plus.Families.records Plus.Basis.counts Plus.Basis.five Plus.proposals
  Plus.Certified.realized Plus.Basis.offer Plus.Families.short Plus.Families.large
  Plus.family_upper Plus.all_proposals Plus.every_cost""".split())
FROM_BOTH = set("""Plus.Certified.best Plus.Certified.all_winners Plus.Certified.affine_law
  Plus.Certified.threshold Plus.below_lane Plus.above_lane Plus.floor_pos Plus.floor_all
  Plus.maximum_exists Plus.lower_count Plus.Extended.offer Plus.Bounds.pointwise
  Plus.Bounds.upper Plus.Bounds.top_unique Plus.Bounds.positive Plus.Bounds.all Plus.Bounds.sharp
  Plus.Extended.strict_except short_behind Evidence.comparison Evidence.loses Evidence.every
  Evidence.onset Evidence.joint Evidence.time_threshold Evidence.count_threshold Evidence.short_max
  Evidence.short_unique Evidence.short_iff Evidence.joint_iff Evidence.joint_threshold
  Evidence.one_gap""".split())


def expected(groups):
    def group(name):
        return {PRE+n+"_ok"+END for n in [name,*groups[name]]}

    def names(s):
        return {PRE+"Radius."+n+END for n in s.split()}

    def cost(n):
        return {PRE+"Cost."+n+END}

    release = DEEP | SHORT
    prices = names("long_ok seventh_ok")
    rivals = names("rival_ok")
    proof = group("RadiusNear") | group("RadiusRays") | prices | names("blank_ok short_ok")
    extra = proof | group("RadiusFast") | group("RadiusLimits") | names("Plus.blank_ok")
    bills = extra | names("Plus.families_ok Plus.bins_ok Plus.crossing_ok")
    sharp = extra | rivals | names("Plus.unit_ok Plus.origin_ok Plus.rival_ok") | cost("schedule_ok")
    table = {}
    def add(decls, deps):
        for decl in decls.split():
            table["Radius."+decl] = deps
    add(" ".join(FROM_DEEP), DEEP)
    add(" ".join(FROM_SHORT), SHORT)
    add(" ".join(FROM_BOTH), release)
    for key in RUNS:
        table[key+"_ok"] = group(key)
        for member in groups[key]:
            table[member+"_ok"] = {PRE+member+"_ok"+END}
    add("rivals", rivals)
    add("logged", prices)
    add("beats_at_863", DEEP | cost("jump_ok"))
    add("deep_formula top_formula top_saturates", DEEP | prices)
    add("beats_at_1644", DEEP | prices | rivals)
    add("Plus.all_proposals Plus.every_cost", SHORT | names("Plus.bins_ok Plus.families_ok short_ok"))
    add("Plus.crossings", names("Plus.crossing_ok"))
    add("Plus.zero_value", names("Plus.origin_ok"))
    add("Plus.rival_price Plus.rival_formula", names("Plus.rival_ok") | cost("schedule_ok"))
    add("evidence", proof)
    add("every onset joint Plus.maximum", proof | release)
    add("time_threshold", proof | release | cost("jump_ok"))
    add("short_max short_iff count_threshold joint_iff joint_threshold one_gap", proof | release | rivals)
    add("Plus.extended", extra)
    add("Plus.certified", bills)
    add("Plus.limits", sharp)
    add("Plus.remainder Plus.remainder_positive Plus.remainder_sharp Plus.upper_unique", sharp | release)
    add("Plus.budget Plus.budget_winners Plus.budget_tail Plus.budget_threshold", bills | release)
    for module in ("PlusData", "RadiusData"):
        for key in module_theorems(HERE / (module+".lean")):
            table[key] = {PRE+key+END}
    for key in "schedule_ok shallow_ok failure_time_ok jump_ok early_ok".split():
        table["Cost."+key] = cost(key)
    return table


def audit(report, required, groups):
    parsed,native = check.read_axioms(report,required)
    if set(parsed) != {PRE+n for n in required}:
        raise ValueError("Unexpected declarations in the audit output.")
    want = expected(groups)
    for key in required:
        got = parsed[PRE+key] - check.STANDARD
        allowed = want.get(key,set())
        if got != allowed:
            raise ValueError(f"Bad dependencies in {key}: extra {got-allowed}, missing {allowed-got}")
    return native


class Builder(check.Builder):
    audit = staticmethod(audit)
    native_modules = NATIVE

    def __init__(self, work, options):
        super().__init__(work, options)
        self.kernels = kernels_for(options.mode, options.part)
        self.library = lambda: check.library_name().replace("ExFullKernel",self.kernels[-1])

    def compile(self,name):
        # RadiusPartition is a mathematical proof, never a numbered shard.
        if name == "RadiusPartition":
            return self.run(name, self.lean, "-j1", f"-M{self.opts.memory}",
                            "-o", name+".olean", name+".lean")
        return super().compile(name)

    def build(self,order,groups):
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
            raise ValueError("Incomplete module list in the radius proof.")


if __name__ == "__main__":
    check.main(MODES,generate,Builder,__doc__)
