"""Two self-contained replays of the window-count observation appendix.

Use --mode kernel to check the sharp threshold and the abstract diagonal
argument without any compiler-backed computation. The default --mode sample
adds the 8011 ray witnesses. No census or large batch run is needed.
"""
from pathlib import Path
import shutil

import check
import cost_check

MODES = {"kernel": ("ObsSelection",), "sample": ("MainObservation",)}
PURE = """counted_at visible inside shorter nested length_le all_bad Counted.bound
          Counted.early forever eventually14 no_board plateau equal_iff growth
          saturates one_step small_zero exact_boundary exact_offset
          pick Series.refineStage Series.columns Series.common""".split()
GENERIC = """zero_cost unpriced initial_reads""".split()
RAY = """critical_exact price_bound common_prices finite_illusion""".split()
EXTRA = {
    "lean": "GuardData Guard Collision Forcing Tracks Axis Boundary MainGuard",
    "lean13": "Branches13 Conflict13 Finite13 Period13 Sharp13 Main13",
}


def additional_sources(aux: Path):
    for folder, names in EXTRA.items():
        for name in names.split():
            source = check.HERE.parent / folder / (name + ".lean")
            shutil.copyfile(source, aux / source.name)
    return []


def generate(work: Path, mode: str, part: str | None = None):
    if part:
        raise ValueError("There are no large native batches in this appendix.")
    roots = MODES[mode]
    order, groups = check.materialize(work, [cost_check.KERNELS[-1], *roots],
        {"Prior": additional_sources}, cost_check.NATIVE,
        projection=cost_check.projected if mode == "kernel" else None)
    names = PURE if mode == "kernel" else PURE + GENERIC + RAY
    required = ["Observation." + n for n in names]
    check.print_axioms(work, roots, required)
    return order, groups, required


def audit(report: str, required, groups):
    results, native = check.read_axioms(report, required)
    prefix = "Langton.Exclusion."
    if set(results) != {prefix + k for k in required}:
        raise ValueError("Unexpected declarations in the observation report.")
    for name in required:
        key = name.removeprefix("Observation.")
        allowed = set()
        if key in RAY:
            allowed = {"jump_ok"} if key == "price_bound" else {"jump_ok", "critical_ok"}
        wanted = {prefix + "Cost." + s + "._native.native_decide.ax_1_1" for s in allowed}
        actual = results[prefix + name] - check.STANDARD
        if actual != wanted:
            raise ValueError(f"Unexpected native dependencies for {name}. Got {actual}.")
    return native


class ObservationBuilder(cost_check.Builder):
    audit = staticmethod(audit)


if __name__ == "__main__":
    check.main(MODES, generate, ObservationBuilder, __doc__)
