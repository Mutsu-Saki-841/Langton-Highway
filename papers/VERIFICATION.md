# Verification by claim

[Series](README.md) · [Review notes](REVIEW.md) · [Concordance](COVERAGE.md) · [Handbook](09-verification-handbook/main.pdf)

Start with a precise claim and the hypotheses in its source. For Lean, inspect the declaration, the build mode and the recorded axioms together. A reduced build may retain premises that a separate computation discharges.

## Evidence used in the series

| Label | Evidence | Limit of the check |
|---|---|---|
| T1 | Lean 4 kernel, standard axioms only | Covers the named declaration with its hypotheses. The usual reported axioms are `propext`, `Classical.choice` and `Quot.sound`. |
| T2 | Lean 4 with native evaluation | Relies on the compiler and the native computation in addition to the kernel. Counts refer to dependencies of a declaration, not counts of mathematical theorems. |
| T3 | Programs, enumeration or finite certificates | Check inputs, endpoints, exact arithmetic, search bounds and the link between finite cases and the stated problem. |
| T4 | Written mathematical argument | Check the derivation and any external lemmas. A checked example alone does not justify an infinite conclusion. |

Labels describe kinds of evidence. A single argument can use several. The IDs T001–T233 in the [concordance](COVERAGE.md) refer to book entries.

## Lean 4.30.0 entry points

| Claim | Declaration or source | Scope |
|---|---|---|
| 14-letter guard and 13-letter dichotomy | [`Langton.Guard.minimalWindow`](../research/advance/lean/MainGuard.lean) · [`Langton.Thirteen.dichotomy` and `zeroThirteen`](../research/advance/lean13/Main13.lean) | See [Paper II](02-local-legality/verification.md) for the distinction between initial and eventual legality. |
| Nine-letter attraction, bounds and maxima | [`Langton.Nine`](../research/advance/lean-nine/MainNine.lean) · [Kernel record](../research/advance/lean-nine/kernel-check.txt) | T1 in the audited mode. There are 13 reports in MainNine and 95 distinct declarations across the build. A temporary Standard.lean uses `decide` for the dictionary size. |
| Strip insertion and positive constructions | [Pump](../research/formal/Pump.lean) · [Audit](../research/formal/Audit.lean) | Inspect the axiom output for each result. A positive family proves existence, even when the domain-wide exclusion requires more computation. |
| Seven-cell family and conditional exclusion | [MainKernel](../research/advance/lean-exclusion/MainKernel.lean) · [Audit guide](../research/advance/lean-exclusion/AUDIT.md) | The reduced kernel build audits 28 declarations. The general exclusions retain coverage and finite checks as hypotheses. |
| Three-domain entry and classification | [MainExclusion](../research/advance/lean-exclusion/MainExclusion.lean) · [Full declaration table](../research/advance/lean-exclusion/AXIOMS.tsv) | T2. `all_enter` has 349 native dependencies and `classification` has 350. Among 109 audited declarations, 49 have none. |
| Radius thresholds and budget growth | [MainRadius](../research/advance/lean-radius/MainRadius.lean) · [`Langton.Exclusion.Radius.Joint.growing`](../research/advance/lean-radius/MainJointBounds.lean#L50) · [Merged audit](../research/advance/lean-radius/FULL-AXIOMS.tsv) | T2 for the full results. Of 981 declarations, 593 have no native dependencies and 388 have some. `onset` and `joint` each use 304. The two thresholds each use 305. |
| Four inverse-problem families | [`Langton.Four.result`](../research/advance/prices/cross/FourFamilies.lean) · [Finite checks](../research/advance/prices/cross/FourReplay.lean) | T2 for the four-family result. The finite tests feed an induction. They do not settle all minimum-mass questions. |

## Reproduce from the repository root

The first two commands verify file digests and the licence map. The next two check selected calculations and compare archived census summaries. The last runs the 173-command suite, which also requires Node.js and a C++17 compiler. Use a fresh log directory for each run. See the [reproduction guide](../guide/reproduce.md) for compiler options.

```sh
python -B verify.py
python -B license_inventory.py --check
python -B research/review/check.py quick
python -B research/review/census.py
python -B research/review/check.py all --jobs 2 --log ../langton-regular
```

The following Lean checks use a clean temporary build. Make `lean` and `leanchecker` from Lean 4.30.0 available on the search path. Keep the [nine-letter](../research/advance/lean-nine/README.md), [exclusion](../research/advance/lean-exclusion/README.md) and [radius](../research/advance/lean-radius/README.md) build instructions alongside the output.

```sh
python -B research/advance/lean-nine/check.py --replay
python -B research/advance/lean-exclusion/check.py --mode kernel --replay
python -B research/advance/lean-radius/radius_check.py --mode kernel --replay
python -B research/advance/lean-radius/joint_check.py --mode kernel --replay
python -B research/advance/lean-radius/joint_check.py --mode intervals --replay
```

For the original 34-module suite, run `python -B research/formal/check.py --jobs 2`. The script builds in an empty directory and prints the axiom audit.

A full native build requires the additional tools and resources described in the build instructions. For census replay from raw inputs, see [REPRODUCE.md](../research/REPRODUCE.md). The [original internal audit](../research/review/AUDIT.md) and [this compilation review](REVIEW.md) cover different runs.

## Evidence by topic

[Escape times](01-escape-times/verification.md) · [Local legality](02-local-legality/verification.md) · [Templates](03-finite-templates/verification.md) · [Languages](04-formal-languages/verification.md) · [Reconstruction](05-entropy-reconstruction/verification.md) · [Spatial growth](06-spatial-growth/verification.md) · [Classification](07-translation-classification/verification.md) · [Inverse problems](08-inverse-problems/verification.md) · [Handbook](09-verification-handbook/verification.md)
