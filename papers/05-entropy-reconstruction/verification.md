# Checking Paper V

[Paper V](README.md) · [Evidence tiers](../VERIFICATION.md) · [Coverage table](../COVERAGE.md)

## Selected finite checks

Run each line from the repository root in Python 3.10 or later with assertions enabled. The scripts use the standard library. Each should exit with status 0 and finish with `PASS`.

~~~sh
python -B research/advance/reconstruction/check.py
python -B research/advance/reconstruction/bridges.py
python -B research/advance/reconstruction/decks.py
python -B research/advance/reconstruction/sparsecheck.py
python -B research/advance/five-other/narrow/front/sweep9/jointfibre.py
python -B research/advance/link/turncheck.py
~~~

| Part | What the check covers | Further evidence |
|---|---|---|
| I | The first three scripts check the renewal data, bridge encoding and finite reconstruction examples. The independent bridge counts are compared on the common range 1–62. | [Enumeration sources](../../research/advance/reconstruction/README.md) · [Audit corrections](../../research/review/AUDIT.md) |
| II | The sparse checker tests two million-step readings at mass 1,000 and deck length 2,048. The fixed first-visit black site in the hull argument is (11, 3). The lower bound on the size of the class uses a counting argument. | [Sparse construction](sections/sparse-order.tex) |
| III | The joint-fibre checker tests the parity adjustment, sample placements and large parameter formulas. The largest examples use formulas rather than full trajectory replay. | [Passes and modifications](../../research/advance/five-other/narrow/front/sweep9/) · [Small-radius proof](sections/front-compact.tex) |
| IV | The turn checker tests 125 cases by default. Without the replay executable it prints `independent C++ False`. | [Optional C++17 replay](sections/turns-audit.tex) · [Price calculations](../../research/advance/link/fast.py) |
| V | Separate scripts test weak compositions and stripe geometry. The quadratic family has $r_m=520m+7042$ and $N_{r_m}=E=2080m^2+31748m+36007$. | [Weak compositions](../../research/advance/link/mixed.py) · [Growing stripes](../../research/advance/five-other/narrow/cycles/growing.py) · [Saturation proof](sections/05c-add34-quadratic.tex) |

## Scope

The T3 finite checks and replay examples support the T4 mathematical arguments. They do not establish the asymptotic statements by themselves. [Reproduction instructions](../../research/advance/link/README.md) distinguish transcript checks from full trajectory replay. No full Lean formalization of Paper V is claimed.
