# Checking Paper IV

[Paper IV](README.md) · [Evidence tiers](../VERIFICATION.md) · [Coverage table](../COVERAGE.md)

## Selected finite checks

Run each line from the repository root in Python 3.10 or later with assertions enabled. The scripts use the standard library. Each should exit with status 0 and finish with `PASS`.

~~~sh
python -B research/advance/language/recheck.py
python -B research/advance/profiles/ports.py
python -B research/advance/profiles/price.py
python -B research/advance/profiles/nine/check.py
python -B research/advance/profiles/nine/stream.py
~~~

| Part | What the check covers | Further evidence |
|---|---|---|
| I | The language checker reconstructs the series from archived tables. It reports an increment of 165 every 28 steps from length 177 for width 13, and a constant 107 from length 126 for width 14. | [Enumeration and table generation](../../research/advance/language/README.md) |
| II | The phase tests give 102, 101, 88, 60, 32 residues. The least-cost departure check gives a unique surviving branch for each width 14–21. | [Profile calculations](../../research/advance/profiles/README.md) · [Leading coefficient proof](sections/profiles-budget.tex) |
| III | The nine-letter checker rebuilds the graph, tests local joins and verifies the histogram minor of determinant −1. | [Geometry and histogram notes](../../research/advance/profiles/nine/NINE.md) · [Upper bound](sections/nine-p-upper.tex) · [Lower bound](sections/nine-p-lower.tex) |
| IV | The streaming checker verifies finite disjointness examples. The general memory bound uses a mathematical reduction. | [Streaming](../../research/advance/profiles/nine/STREAM.md) · [Growth estimates](../../research/advance/profiles/nine/GROWTH.md) |
| V | Check the contact rules and resource counts separately from the pressure estimates. | [Mass and area](../../research/advance/profiles/nine/MASS.md) · [Resource checks](sections/nine-r-audit.tex) |

## Scope

These finite checks support T3 computations. The asymptotic estimates, language classifications and information bounds also require T4 arguments. Relevant T1 facts from Paper II include [fourteen-letter sufficiency](../../research/advance/lean/MainGuard.lean), [the finite-support thirteen-letter criterion](../../research/advance/lean13/Main13.lean) and [nine-letter attraction](../../research/advance/lean-nine/MainNine.lean). The scripts above do not run Lean or formalize the counting results.
