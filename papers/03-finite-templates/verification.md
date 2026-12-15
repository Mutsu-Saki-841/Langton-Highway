# Paper III verification guide

[Paper overview](README.md) · [Cross-volume index](../COVERAGE.md) · [Evidence tiers](../VERIFICATION.md)

Paths below are relative to [research/advance](../../research/advance/) unless stated otherwise. T numbers with three digits identify rows in the cross-volume index. T3 denotes a finite computation or certificate and T4 denotes the mathematical argument connecting the checks to the result. The commands sample the evidence. They do not reproduce every search.

## Chapters 15 and 27

| Book rows | Paper labels | Evidence |
|---|---|---|
| T097–T098 | `cnorm:main`, `cnorm:change` | T3 + T4. [Cut lemma](sections/02-cuts-gaps.tex), [templates](sections/03-templates-presburger.tex), `normal/bands.py`, `normal/audit/check_local.py` and `normal/check.py`. Selected nine-letter implications come from [Paper II](../02-local-legality/verification.md). |
| T099–T100 | `cnorm:prefix`, `cnorm:box` | T3 + T4. [Prefix estimates](sections/04-prefix-radius.tex), `compact-eight/escape.py` and `normal/clip_check.py`. `normal/gaps.py` is the query implementation. |
| T101–T102 | `cnorm:affine`, `cnorm:ray` | T4. [Affine motions](sections/05-dichotomy.tex) and [normal form notes](../../research/advance/normal/NORMAL.md). The modulo-four split matters for general affine motions. |
| T178 | `rk:th` | T3 + T4. [Threshold argument](sections/06a-rank-thresholds.tex), `rank/law.py` and the searches `minima.cpp`, `lower.cpp`, `depart.cpp` in `rank/`. |
| T179 | `rk:derivative` | T3 + T4. [Derivative, seams and short lengths](sections/06b-rank-finite-seams.tex), [audit notes](../../research/advance/rank/audit/README.md), `rank/audit/seams.py` and `rank/audit/exclude.py`. Short-window searches also use `rank/subcritical.cpp`, `first.cpp` and `recount.cpp`. |

## Replay and interpretation

The [overview](README.md#selected-checks) gives three short checks. For a large-coordinate query and the extended catalogue check, run from the repository root.

```sh
python -B research/advance/normal/gaps.py "[[-20000000000000145,-20000000000000117]]" 21 100000 5 9 14 21 104 3000000000000000000
python -B research/advance/rank/verify.py --full
```

The budgeted procedure can reject a seed because it exceeds the defect budget. Such rejection leaves its eventual entry unresolved. The [rank verifier](../../research/advance/rank/verify.py) checks positive certificates, order and saved catalogue data. It does not regenerate the C++ searches or independently exclude all cheaper seams.

For the first derivative the identity is $`X'_{m,B}\cap\mathcal U=D(U_{m,B})=\bigcup_{t=1}^{11}U_{m-t,B-c_t(k)}`$. A bridge using **at most** $t$ cells suffices. For higher derivatives, keep the stated ambient-space qualifications at short lengths. Deciding the ray branch uniformly for an arbitrary shape remains open.
