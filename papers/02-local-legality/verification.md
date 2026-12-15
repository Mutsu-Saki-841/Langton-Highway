# Paper II verification guide

[Paper overview](README.md) · [Cross-volume index](../COVERAGE.md) · [Evidence tiers](../VERIFICATION.md)

Paths below are relative to [research/advance](../../research/advance/) unless stated otherwise. T numbers with three digits identify rows in the cross-volume index. T3 denotes a finite computation or certificate and T4 denotes the mathematical argument connecting the checks to the result. The commands sample the evidence. They do not reproduce every search.

## Lean replay

T1 means kernel verification of the named Lean statements against standard axioms. In the archived [Lean 4.30.0 audit](../../research/advance/lean-nine/kernel-check.txt), 95 distinct declarations were checked across the build. [MainNine.lean](../../research/advance/lean-nine/MainNine.lean) requests 13 reports. Its default audited build uses a temporary kernel-checked version of the standard-word facts. The [build guide](../../research/advance/lean-nine/README.md) distinguishes this from the original-standard mode.

Run the following from the repository root with Lean 4.30.0 and `leanchecker` available. The first line only lists inputs. The second builds and replays the import closure with `leanchecker --fresh`.

```sh
python -B research/advance/lean-nine/check.py --list
python -B research/advance/lean-nine/check.py --replay
```

| Results | T1 entry points |
|---|---|
| T057, immediate recognition | `lean/MainGuard.lean`, `Langton.Guard.minimalWindow` |
| T044, 13-letter dichotomy and finite-support case | `lean13/Main13.lean`, `Langton.Thirteen.dichotomy` and `Langton.Thirteen.zeroThirteen` |
| T044–T045, T048, nine-letter attraction and maxima | `lean-nine/MainNine.lean`, `Langton.Nine.sameLast`, `attraction`, `exactMaximum` and `uniqueMaximum` in the same namespace |
| T056, sharpness of the uniform window threshold | `Langton.Nine.uniformEntryIff`, `lean-nine/NineEntryDelay.lean` and `lean-nine/NineEntryCount.lean` |

These checks cover specific formal statements. They do not establish the entire census of 8-legal readings or the quantitative finite-prefix estimates.

## Mathematical arguments and finite checks

| Book rows | Evidence and scope |
|---|---|
| T044–T056 | The compact return-word proof uses `compact-nine/verify.py` and [reverse trees](../../research/advance/lean-entry/THREE-TREES.md). The separate finite-prefix control uses `local/nine_linear.py` and `local/nine-linear-scores.txt`. The infinite-support extension uses `compact-nine/sparse.py` and `compact-nine/sparse.txt` with the count divided by the radius. |
| T057–T070 | `sharp/AFFINE.md`, `sharp/fourth/FOURTH.md` and `local/deficit.py` document conversion, supporting lines and deficits. |
| T071–T076 | `area/ratio/verify.py`, `short.py`, `three.py` and `folds.py` in that directory check different parts of the two-window law. The ratios $16/5$ and $9/5$ for 10 and 11 to 12 apply to finite seeds. |
| T077–T081 | `balance/verify.py`, `middle.py`, `turns.py` and `long.py` in the same folder cover the population bounds. |
| T087–T090 | `eight-general/budget.cpp` and `check_budget.cpp` are the large searches. `eight-general/check.py` checks the catalogue and witnesses, without repeating that exhaustion. |
| T091–T094 | `eight-general/horizon.cpp`, `record.cpp` and `compact-eight/speed.c`, `frontier.c` support the horizon, speed and active-support arguments. [Quadratic escape](../../research/advance/compact-eight/ESCAPE.md) uses `compact-eight/escape.py`. |
| T095–T096 | `compact-eight/check.py` and `strips.txt` check the growth barrier for nonzero bounded-below square potentials and the obstruction to uniform drop per nine-letter defect for arbitrary fixed shapes. |

The T3 checks above require the accompanying T4 proofs. For example, the [escape proof](sections/07b-delay-front-active.tex) charges distinct **starts** of bad 21-windows. The windows themselves can overlap.
