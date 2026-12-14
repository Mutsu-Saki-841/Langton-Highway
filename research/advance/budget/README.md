# Five-window budgets for translated square patches

This folder extends the archived Langton ant census. [THEOREM.md](THEOREM.md) gives the sharp short-window laws and the onset and runner-up calculations. [INVERSE.md](INVERSE.md) gives a complete high-cost ranking for every length. [HIGH.md](HIGH.md) treats reconstruction by the entire read word, by the onset and additional counts, and on finite fibres. [ALL-LENGTHS.md](ALL-LENGTHS.md) determines when one placement wins at every length and which lists of lengths can test that property.

All commands below run from the **langton-three** project root. The scripts require Python 3.10 or newer with its standard library. The trajectory replays also need a C++17 compiler with threads and filesystem support. The [audit record and archive inventory](AUDIT.md) identify the files actually checked, the independent parts of the calculation and the cross-check totals.

## Fast decoder

For direct use, copy only [decode.py](decode.py) and [data/decoder.csv.gz](data/decoder.csv.gz), preserving the subdirectory. These commands recover a whole ray, one absolute anchor, and all four boundary placements respectively.

```sh
python -B advance/budget/decode.py 8011 --n18 255374
python -B advance/budget/decode.py 8011 --n6 32002 --onset 303350
python -B advance/budget/decode.py 3795 --n18 122684
```

The first argument is the exact value of $N_5$, at least 3795. [EXAMPLES.md](EXAMPLES.md) gives the full output of ten commands, including rejection of empty inverse images. The calculations use arbitrary-precision integers.

## Small checks

For a portable witness demonstration run `python -B advance/budget/direct.py`. That single file needs no project data or imports. It simulates 25 placements from time zero, checks the infinite continuation after the specified onset and searches the actual read words for the large collisions. One pair agrees at length 786134 and differs by exactly one at length 786135. Another group of four produces the very same infinite word. This verifies the examples alone.

```sh
python -B advance/budget/hashes.py
python -B advance/budget/frontier.py --at 300
python -B advance/budget/verify.py
python -B advance/budget/exact.py
python -B advance/budget/inverse.py --replay
python -B advance/budget/stability.py
python -B advance/budget/high.py
python -B advance/budget/finite.py
python -B advance/budget/verify_spectra.py
python -B advance/budget/lanes.py
python -B advance/budget/test_decode.py
python -B advance/budget/cutoff.py
python -B advance/budget/all_lengths.py
python -B advance/budget/test_basis.py
python -B advance/budget/verify_common.py
```

The first command checks the files. Use `--logical` for recompressed outputs. The second reconstructs the published finite frontier and the affine tail from the compact representatives, compares them with the published files, and evaluates any specified nonnegative integer budget. The third uses a separate optimizer and directly bounds every retained candidate at its first feasible tail budget. The following checks cover exact-cost optimization, the inverse classification, second places, the additional high-fibre collision tables, the half-rays and the decoder. The final four verify the end length, common winners and minimal tests, including a separate calculation starting from every low-cost onset maximizer. The `--replay` flag is also available on `high.py`, `finite.py`, `cutoff.py` and `all_lengths.py` for direct simulation of their witnesses.

For a plain Python trajectory replay of every displayed first-place anchor, the additive equality witnesses, the bounded onset winners and the selected alternate witnesses, run

```sh
python -B advance/budget/verify.py --replay
```

These quick checks take the reductions as input. To verify their completeness against the whole infinite domain, use the two independent full checks below together with the strip insertion lemma in `paper/langton.tex`. Neither large replay requires a network connection. Choose the worker count to fit the machine. The examples use four. Windows builds set process priority below normal.

## First replay and reduction

Use an empty scratch directory. The first command creates it. Choose a separate output folder to leave the distributed data untouched.

```sh
python -B advance/budget/prepare.py
c++ -O3 -std=c++17 -pthread advance/budget/budget.cpp -o tmp/advance-budget/budget
tmp/advance-budget/budget 4 tmp/advance-budget all
python -B advance/budget/combine.py --out tmp/advance-budget/result --sidecar tmp/advance-budget/result/ray-counts.csv.gz
python -B advance/budget/frontier.py --data tmp/advance-budget/result --write
python -B advance/budget/exact.py --data tmp/advance-budget/result --write
python -B advance/budget/inverse.py --data tmp/advance-budget/result --write
python -B advance/budget/verify.py --data tmp/advance-budget/result
```

On Windows add `.exe` to the compiler output and executable path. For example, `zig c++ -O3 -std=c++17 advance/budget/budget.cpp -o tmp/advance-budget/budget.exe` works with Zig 0.14.1. A successful `all` run produces `r4x4.csv` and `n00.csv` through `n15.csv`. Each unit commits a temporary file by rename only on success. Repeating the executable with `all` resumes missing units, provided its existing scratch files come from the same input and source version. A single named unit can be rerun in a fresh scratch directory. The special `bench` unit covers 25 masks and does not count toward the full run.

The driver `budget.cpp` imports the independent board and template tests in `audit/check.cpp`. It starts at first contact using immutable blank-board snapshots. For each replay it maintains six exact 20-bit counters and checks the final ten-window count against a separate one-window observer. It reconstructs all branch increments and verifies the prescribed cut certificates, residues and exceptional prefixes. The reducer checks the archived per-mask counts, positions of the onset and six window maxima, and per-unit replay totals. The raw records are deterministic across worker schedules.

## Independent full audit

This can run directly against the distributed certificate. To check a freshly generated reduction, pass `--data tmp/advance-budget/result` to both invocations of `review.py` and to `stability.py` and `verify.py`. On the second invocation of `review.py` and the first invocation of `stability.py` for a new output directory add `--write`. The default action compares the published files byte for byte, decompressing the onset tables first.

```sh
python -B advance/budget/review.py --prepare
c++ -O3 -std=c++17 -pthread advance/budget/review.cpp -o tmp/advance-budget/reviewer
tmp/advance-budget/reviewer 4 tmp/advance-budget/review all
python -B advance/budget/review.py
python -B advance/budget/stability.py
python -B advance/budget/verify.py --replay
```

The audit uses the original `census.cpp` board with a separate Cartesian path, explicit turn states, full replay from time zero and a fresh search for each pair of matching cuts. It builds its own near set and ray representatives geometrically. It checks every observed root against the original ray record and sidecar, and tests **every** replay against the claimed exact-cost caps. Every equality must name a published co-winner with matching trajectory data. Every recorded co-winner must be reached, and no record may be used twice. A cap too low fails when a point exceeds it. A cap too high fails with a spurious or mismatched witness. The final histogram is compared cell by cell with the first replay.

The audit independently accumulates the maxima of the onset at every exact five-window cost and the alternative isolated-point maxima that exclude the target placement. This additional computation feeds `onsets.py` and `stability.py`. To inspect completed checkpoints, `python -B advance/budget/review.py --partial` verifies each unit against the archived mask totals and predicted count of tight witnesses. To resume the independent audit, repeat the compiled program with `all` and reuse its already prepared scratch directory. Do not repeat `--prepare` in a partially completed directory.

## High-cost inverse certificate

After the two full replays, `high.cpp` can verify the supplied inventory after reading only that file. Its `check` mode reconstructs the individual isolated placements and ordinary roots by the full-from-zero observer. Then `high.py` checks the counts in each separate class and exact-cost bin against the full histogram. This is sufficient for completeness. Replaying all isolated profiles additionally checks the input used for finite-fibre decoding.

```sh
c++ -O3 -std=c++17 -pthread advance/budget/high.cpp -o tmp/advance-budget/high
c++ -O3 -std=c++17 -pthread advance/budget/high_profiles.cpp -o tmp/advance-budget/high_profiles
tmp/advance-budget/high 4 check advance/budget/data/high.csv
python -B advance/budget/high.py --replay
tmp/advance-budget/high_profiles 4 advance/budget/data/high.csv tmp/advance-budget/high-profiles.csv
tmp/advance-budget/high_profiles 4 advance/budget/data/high.csv tmp/advance-budget/high-ordinary.csv ordinary
python -B advance/budget/finite.py --raw tmp/advance-budget/high-profiles.csv --replay
python -B advance/budget/verify_spectra.py
python -B advance/budget/lanes.py --raw tmp/advance-budget/high-profiles.csv tmp/advance-budget/high-ordinary.csv
python -B advance/budget/test_decode.py
```

The second profile command checks levels zero through nine on every high ordinary ray. At lengths up to 19 the excursion theorem of `paper/langton.tex` gives zero increment from level nine onwards. The raw mode of `lanes.py` checks agreement on the initial levels, inserts the positive-ray formulas, and reproduces the entire table used by the decoder. Its default mode uses this table to verify the arithmetic classification. The trajectory coverage comes from the raw mode. The decoder test round-trips 7,191 placements and passes a 5,001-digit cost through its command line.

For regeneration, the first replay already knows the maximum $N_5$ separately for the near and ray parts of each mask. The scan uses this to repeat only the mask groups that can meet the cutoff. The first two commands below construct and check the inventory. The profile output must use a fresh filename if it already exists.

```sh
tmp/advance-budget/high 4 scan tmp/advance-budget tmp/advance-budget/high.csv
tmp/advance-budget/high 4 check tmp/advance-budget/high.csv
python -B advance/budget/high.py --raw tmp/advance-budget/high.csv --data tmp/advance-budget/result --write
tmp/advance-budget/high_profiles 4 tmp/advance-budget/high.csv tmp/advance-budget/high-profiles.csv
tmp/advance-budget/high_profiles 4 tmp/advance-budget/high.csv tmp/advance-budget/high-ordinary.csv ordinary
python -B advance/budget/finite.py --raw tmp/advance-budget/high-profiles.csv --data tmp/advance-budget/result --write
python -B advance/budget/verify_spectra.py --data tmp/advance-budget/result
python -B advance/budget/lanes.py --raw tmp/advance-budget/high-profiles.csv tmp/advance-budget/high-ordinary.csv --data tmp/advance-budget/result --write
```

## All-length common maximizers

The independent [strip calculation](../strips/STRIPS.md) supplies the positive-ray coefficients for all the inverse and common-optimizer results. Run `python -B advance/strips/check_strips.py` to verify it. To rebuild the low-cost tables, first run the separate [all-window observer](../global/surface.cpp) and supply the folder with its 16 complete near units. Use the new result folder after the first and second replays above.

```sh
python -B advance/budget/cutoff.py --data tmp/advance-budget/result --write
python -B advance/budget/all_lengths.py --raw tmp/advance-root --data tmp/advance-budget/result --write --replay
python -B advance/budget/test_basis.py --data tmp/advance-budget/result --write
python -B advance/budget/verify_common.py --data tmp/advance-budget/result
```

The raw inputs for the low-cost tables are the per-unit `F` records for lengths 6 through 19 and `C` records for the remaining lengths. Only the exact groups of cost at most 198 are used. The profile reduction and common-winner tests are separate from the full budget envelope builder.

## Negative tests

After compiling both binaries and preparing the review directory, use

```sh
python -B advance/budget/test_checkers.py
```

This compares the first checker's 25-mask output across thread counts. It tests the second checker on those masks and presents four deliberately damaged inputs in fresh temporary directories. They alter a ray count, alter an onset, omit an optimizer while preserving the cap, and add a fictitious optimizer. The original inputs are read only.

## Certificate files and dependencies

The distributed folder contains seven Markdown documents, the C++ and Python sources, four hash manifests, and the files in `data/`. The manifests give exact paths. Generated executables, large raw unit logs and temporary directories are unnecessary for the arithmetic checks.

| Result | Input files beyond this folder | Main certificate inside `data/` |
|---|---|---|
| Per-cost bounds and ties | For regeneration, `audit/check.cpp`, `census.cpp`, the archived shape and branch tables, and the window audit. The small arithmetic check uses `counts/blank.txt`. | `counts.csv.gz`, `representatives.csv.gz`, `ray-counts.csv.gz`, `review-units.csv` |
| Onset and second place | The same second replay | `onset-bins.csv.gz`, `onset-exact.csv.gz`, `onset-frontier.csv`, `alternates.csv`, `stability.csv` |
| High-cost ordering and inversion | `advance/strips/budget-coefficients.csv`, `short-roots.csv` and their trajectory checker | `inverse-bases.csv`, `fibres.csv.gz`, `high.csv`, `equal-profiles.csv.gz`, `finite-profiles.csv.gz`, `equal-lengths.csv`, `finite-pairs.csv` |
| Half-rays and direct inverse queries | The high-cost verification uses `census.cpp` and the same strip coefficients. The fast decoder has no project dependency outside this folder. | `decoder.csv.gz`, `lane-laws.csv`, `lanes.csv` |
| Common maximizers and minimal tests | For regeneration, `advance/global/surface.cpp` and the 16 raw near units. Direct witness checks also use `tools/placement.py` and its imports. | `cutoff-witnesses.csv`, `small-bounds.csv.gz`, `small-profiles.csv.gz`, `all-early.csv`, `all-winners.csv`, `all-defeats.csv` and `test-basis.csv` |

## Integrity

`SHA256SUMS` records the distributed source and output bytes. `SHA256-PLAIN` substitutes the decompressed CSV content of gzip files, so compression-library changes can be distinguished from mathematical differences. `SHA256-INPUTS` records the external project inputs. `SHA256-SURFACE` records the optional global cross-check tables. Use `python -B advance/budget/hashes.py --surface` to verify all four. The ray sidecar has a separate order-sensitive digest in `data/reduction.json`. The SHA-256 checks are for transport and reproducibility. The mathematical checks use exact integer comparisons.

## Optional comparison to the all-length calculation

When the all-length tables in `advance/global/data` are available, `python -B advance/budget/crosscheck.py` compares all 1,437 short-window budget optima and the 199 finite onset optima against that separate representation. The terminal profile at each cost below 199 has slope zero, so its intercept also checks the onset. The command then compares every value at all 199 low budgets through joint saturation and all constant tails. This last check uses two distinct reductions of shared long-profile data.

With both sets of raw outputs, `python -B advance/budget/crosscheck.py --raw tmp/advance-root` compares available near units by exact cost, including the selected coordinates. The complete run checks 57,948 unit-cost bins, 3,184 low-cost onset cells and 22,800 alternative maxima. It also checks every representative-onset maximum and its canonical identity after restoring the positive rays.
