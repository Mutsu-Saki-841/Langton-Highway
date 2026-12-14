"""Independent cost supplement to the exclusion campaign, Lean 4.30.0.

Use --mode kernel for a compiler-free replay of the counting algorithms,
--mode sample for the small examples, --mode proofs to include the
positive witnesses, or --mode all for all 332 supplementary batches.
"""
from __future__ import annotations

from pathlib import Path

import check
from parts import partition

KERNELS = (*check.KERNELS, "ExCostKernel", "ExCostTicks")
GROUPS = {
    "ExCostNear": lambda p: partition(p, "ExCostNear", "catalogue", "Cost.near",
                                      67766, 256, "ExCostKernel"),
    "ExCostRays": lambda p: partition(p, "ExCostRays", "catalogue", "Cost.rays",
                                      67766, 1024, "ExCostKernel"),
}
NATIVE = {*GROUPS, "ExCostExamples", "ExCostTicksData"}
MAIN = {
    "kernel": ("ExCostCases", "ExCostClock"),
    "sample": ("ExCostExamples", "ExCostTicksData"),
    "proofs": ("MainCostWitness", "ExCostFibres"),
    "all": ("MainCostFibres",),
}
CORE = ("""hist10 ten_list prefix5 credit progress raw padding Stop.result rate_ok rates
          coin_ok hist_update coin_split scores_next search_sound trial_sound single_sound
          batch_sound near_sound free_pair trace_sound primary_sound alternate_sound
          bridge_sound along_sound active Census.inactive Census.classify Census.domain
          Census.box clockBit_eq travel_sound trip_sound suffix_sound onset_sound""").split()
PURE = ("""row_bounds deep_strict End.earliest direct_high Census.large_cases Census.only_rays
          last_failure critical_geometry critical_costs critical_values unbounded_8011
          table_checks hot_values distinct_hot Census.six_iff Census.off_rays
          sharp_off_rays sixth_geometry hot_boxes Census.five_square first_curve last_first complete_ray exact_six
          schedule_complete upper_six Census.six_times precise_failure
          Fibre.single_decode Fibre.deep_slot Fibre.deep_code Fibre.deep_decode
          Fibre.decode Fibre.separate Fibre.short_decode Fibre.no_repeat Fibre.total
          Fibre.disjoint Fibre.range Fibre.period""").split()
POSITIVE = ("""flagged champion Census.four Census.exact Census.atMost Census.generalTen
               wins all_winners Fibre.data Fibre.cover Fibre.exact_list Fibre.recover
               Fibre.observations Fibre.observations_unique""").split()
EXAMPLES = ("""blank_ok hot_ok candidates_ok obstruction_ok critical_ok
             schedule_ok shallow_ok failure_time_ok jump_ok early_ok""").split()
WITNESSES = ("""four_needs_8012 caps_attained six_distinct ten_attained ten_last_failure
                critical_line timed_examples timed_winner timed_failure critical_injective
                missing_point infinite_8011""").split()
CLOSED = ("""census joint_extrema ordinary six_only square_five_only large_cases only_rays
             square_max_exact square_max_at_most domain_max_at_most timed_isolates
             exact_fibre decode_pair pair_unique inverse_unique""").split()


def projected(name, text):
    if name == "MotifFive":
        # This proof of the five-letter equivalence needs only the definitions
        # and elementary lemmas, never the native examples in MotifReplay.
        if not text.startswith("import Motif\n"):
            raise ValueError("Review MotifFive imports.")
        return "import MotifCore\n" + text.split("\n", 1)[1]
    return check.core_source(name, text)


def generate(work: Path, mode: str, part: str | None = None):
    roots = [part] if part else list(MAIN[mode])
    order, groups = check.materialize(work, [KERNELS[-1], *roots], GROUPS, NATIVE, part,
                                      projected if mode == "kernel" and not part else None)
    if part:
        required = [part + "_ok"]
    else:
        names = list(CORE) if "ExCostCases" in order else []
        if "ExCostIsolated" in order:
            names.extend(PURE + POSITIVE)
        if "ExCostExamples" in order:
            names.extend(EXAMPLES)
        if "MainCostWitness" in order:
            names.extend(WITNESSES)
        if "MainCost" in order:
            names.extend(CLOSED)
        required = ["Cost." + n for n in names]
    check.print_axioms(work, roots, required)
    return order, groups, required


def audit(report: str, required, groups):
    results, native = check.read_axioms(report, required)
    prefix = "Langton.Exclusion."
    if set(results) != {prefix + k for k in required}:
        raise ValueError("Unexpected or missing declarations in the cost report.")
    both = {name + "_ok" for key, parts in groups.items() for name in [key, *parts]}
    census = both | {"Cost.blank_ok"}
    hot = {"Cost.hot_ok"}
    closed = {
        "census": census, "joint_extrema": census, "ordinary": census,
        "large_cases": census, "only_rays": census, "six_only": census | hot,
        "square_five_only": census | hot, "caps_attained": hot, "six_distinct": hot,
        "four_needs_8012": {"Cost.blank_ok", "Cost.critical_ok"},
        "square_max_exact": census, "square_max_at_most": census,
        "domain_max_at_most": census, "ten_attained": {"Cost.candidates_ok"},
        "ten_last_failure": {"Cost.obstruction_ok"},
        "critical_line": {"Cost.early_ok", "Cost.jump_ok", "Cost.critical_ok"},
        "timed_isolates": census | hot | {"Cost.schedule_ok"},
        "timed_examples": hot | {"Cost.schedule_ok"},
        "timed_winner": {"Cost.candidates_ok", "Cost.shallow_ok"},
        "timed_failure": {"Cost.obstruction_ok", "Cost.failure_time_ok"},
    }
    for name in ("critical_injective", "missing_point", "infinite_8011"):
        closed[name] = closed["critical_line"]
    for name in ("exact_fibre", "decode_pair", "pair_unique", "inverse_unique"):
        closed[name] = closed["timed_isolates"]
    inherited = {*POSITIVE, "exact_fibre", "decode_pair", "pair_unique", "inverse_unique", "joint_extrema", "square_max_exact", "square_max_at_most",
                 "domain_max_at_most", "ten_attained", "timed_winner"}
    for k in required:
        key = k.removeprefix("Cost.")
        if key in CORE + PURE + POSITIVE:
            allowed = set()
        elif key in EXAMPLES or k in both:
            allowed = {k}
        else:
            allowed = closed[key]
        wanted = {prefix + s + "._native.native_decide.ax_1_1" for s in allowed}
        actual = results[prefix+k] - check.STANDARD
        local = {a for a in actual if a.startswith(prefix)}
        if local != wanted or bool(actual-local) != (key in inherited):
            raise ValueError(f"Unexpected computation dependencies in {k}: "
                             f"extra {actual-wanted}, missing {wanted-actual}")
    return native


def library_name():
    return check.library_name().replace("ExFullKernel", "ExCostTicks")


class Builder(check.Builder):
    kernels = KERNELS
    native_modules = NATIVE
    library = staticmethod(library_name)
    audit = staticmethod(audit)


if __name__ == "__main__":
    check.main(MAIN, generate, Builder, __doc__)
