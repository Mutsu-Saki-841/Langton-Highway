# Paper VII · Verification and evidence

[Paper](main.pdf) · [Quick checks](README.md#check-two-placements) · [Series evidence tiers](../VERIFICATION.md) · [Earlier English source](../../research/advance/paper/translation.tex)

## Formal results

The relevant namespaces are `Langton.Exclusion` and `Langton.Exclusion.Radius`. Counts refer to distinct native evaluation declarations used by each named theorem. Several theorems share dependencies.

| Claim | Evidence and scope | Record |
|---|---|---|
| Seven-cell example and coverage framework | T1 for the 28 audited statements in the reduced build. It retains the premises for the full finite check. | [Kernel build and assumptions](../../research/advance/lean-exclusion/AUDIT.md#依赖审计) · [Strip insertion](../../research/formal/Pump.lean#L14) |
| All placements enter and exactly 18 classes are exceptional | T2. `all_enter` uses 349 native declarations (334 + 15), `classification` uses 350 (334 + 16). | [Theorems](../../research/advance/lean-exclusion/MainExclusion.lean#L8-L24) · [Audit](../../research/advance/lean-exclusion/AXIOMS.tsv) |
| Sharp radius thresholds within the 4×4 square | T2. `onset` and `joint` each use 304 native declarations. `time_threshold` and `joint_threshold` each use 305. | [Theorems](../../research/advance/lean-radius/MainRadius.lean#L17-L48) · [Audit](../../research/advance/lean-radius/FULL-AXIOMS.tsv) |
| Unbounded entry time at five-letter budget 199 and above | T2 for the threshold. The exact value at 198 is a separate T3 calculation. | [Budget theorem](../../research/advance/lean-radius/MainJointBounds.lean#L50) · [Numerical proof](sections/03b-add6-budget-cutoff.tex) |

The full merged radius suite reports 981 statements. Of these, 593 have no native dependencies, and 388 depend on 1,589 distinct native checks in total. The compiled evaluations require trust in the Lean compiler and runtime. See the [exclusion](../../research/advance/lean-exclusion/README.md) and [radius](../../research/advance/lean-radius/README.md) packages for full rebuild commands.

## Census, inverse problems and random translations

- **T3 census replay.** The [C++17 replay record](../../research/review/AUDIT.md) covers 249,776,830 near placements, 3,515 preliminary ray points and 2,192,517 induction roots. It reports 4,056,474,277,912 aligned steps and 1,727,756,947,188 actual updates after reusing common blank prefixes. Lean uses an anchor-height cut and counts 255,403,993 near placements. The two enumerations both give 2,192,508 geometric rays before splitting one into ten residue classes.
- **T3 and T4 recovery.** [High-cost inventory](../../research/advance/budget/HIGH.md) and [inverse tests](../../research/advance/budget/INVERSE.md) cover the square. The [larger catalogue comparison](sections/07-exact.tex) treats the extra placement at cost 8,255. The maximizing placement is unique, although different cells within it may tie in distance.
- **T4 conditional on the ray counts.** Choose one of the 57,856 square shapes uniformly and independently choose an integer anchor uniformly in the radius box. [The contact probability](sections/01-core-translation.tex) has leading term 895/(226R), obtained from 1,832,960 geometric rays. This sampling law gives equal weight to translation classes.

The [census comparison](../../research/review/census.py) reads saved records. Use the [reproduction guide](../../guide/reproduce.md) for the larger trajectory checks.
