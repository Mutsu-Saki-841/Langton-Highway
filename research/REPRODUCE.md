# Reproducing the translated-patch calculation

This is the companion package for [A five-bit test for unbounded defects in translated patches of Langton's ant](output/pdf/langton.pdf). The paper describes the induction from finitely many calculations to infinitely many placements. This guide separates direct checks, a fresh census and independent verification. All paths are relative to the unpacked `langton-three` folder.

## Start with the small checks

The smallest standalone example is [output/seven.py](output/seven.py). Run `python output/seven.py 1` with only that file. It checks the seven-cell strip and the mismatch before the permanent tail. Its opening comment gives the induction. It does not use the other scripts or the data tables.

Python 3.10 or newer, standard library only. The first command uses the saved summaries, replays the positive witnesses, checks the marker and cycle tables, independently counts the geometric incidences and checks the sharp inequalities.

```sh
python tools/reproduce.py
python tools/placement.py 1176 -42 -15 --length 5 10 25
python tools/placement.py 4238 -1664 -1635 --length 6 104 85501 85502
python tools/sharp.py --at 1663 6
python tools/sharp.py --at 1664 6 --replay
python tools/longlaw.py
python tools/test_placement.py
```

* [QUERY.md](QUERY.md) describes individual queries at arbitrary translation and length, including the compression of powers of excursion words.
* [LONGWINDOWS.md](LONGWINDOWS.md) proves the formulas on all ten residues of the long ray from the base cases checked by `tools/longlaw.py`. It also gives an independent sufficient bound of 26,484 using only the earlier length-ten finite maxima.
* [SHARP.md](SHARP.md) gives the optimal threshold of 1,664. The four direct checks with `--replay` include both sides of the final reversal. The finite tables and upper-bound computation are still needed to exclude other shapes.
* [formal/README.md](formal/README.md) gives the Lean theorem index, trust assumptions and build command. The Lean layer requires Lean 4.30.0 and the standard library. The remaining checks run independently of Lean.

To verify file integrity in an unpacked archive, run `python tools/bundle.py --verify`. This checks the supplied SHA-256 manifest, not any mathematical claims. The sources and data have no network dependency.

## Rebuild the computational evidence

The native programs require a 64-bit environment with C++17, a standard library and threads. The release runs used Zig 0.14.1 as a C++ compiler on Windows. On a Unix-like system use the following from the project root.

```sh
mkdir -p build
c++ -O3 -std=c++17 -pthread census.cpp -o build/census
c++ -O3 -std=c++17 -pthread cycles.cpp -o build/cycles
c++ -O3 -std=c++17 -pthread peaks.cpp -o build/peaks
python tools/reproduce.py --tri --exe build/census --raw tri-run --threads 4
python tools/reproduce.py --full --exe build/census --cycles build/cycles --raw tmp --threads 8
python tools/peaks.py --exe build/peaks --threads 8
python tools/longlaw.py
python tools/sharp.py --replay
```

For PowerShell with Zig on the path, compile as follows and use the commands above with `.exe` on each executable name.

```powershell
New-Item -ItemType Directory -Path build -Force | Out-Null
zig c++ -O3 -std=c++17 census.cpp -o build/census.exe
zig c++ -O3 -std=c++17 cycles.cpp -o build/cycles.exe
zig c++ -O3 -std=c++17 peaks.cpp -o build/peaks.exe
python tools/reproduce.py --tri --exe build/census.exe --raw tri-run --threads 4
python tools/reproduce.py --full --exe build/census.exe --cycles build/cycles.exe --raw tmp --threads 8
python tools/peaks.py --exe build/peaks.exe --threads 8
```

The `--raw` directory must be new for each simulation. The name `tmp` makes the layout directly usable by the second verifier. For the full run budget for over four trillion ant updates before extra crossing work. Use 1 to 64 threads. Each active census worker maintains a roughly 8 MiB board plus its read log, crossing records and temporary arrays. The high-onset calculation is a much smaller second pass.

The full driver runs all 29 units, checks geometry and coverage, reconstructs the tables in `tmp/report` and compares them to the supplied outputs. CSV comparisons use uncompressed bytes, independent of gzip timestamps and compression levels. JSON is compared after parsing. Rebuild tables from an already complete raw calculation using a new output folder as follows.

```sh
python tools/reproduce.py --report --raw tmp --output second-report --cycles build/cycles --threads 8
```

The main driver does not regenerate `peaks.csv` or `long-law.csv`. The separate `peaks.py --exe` and `longlaw.py` invocations above compare their regenerated tables with the archived results. To explicitly replace those tables with freshly computed values, use the relevant command with `--save` in a working copy. The final `sharp.py` calculation consumes the saved summaries. Its `--save` option rebuilds `data/sharp.json`.

### What is checked

1. `census.cpp` enumerates active near anchors and remote rays. It simulates the ant from time zero, validates an infinite periodic suffix and obtains its earliest onset by scanning backwards. A cut test that fails leaves a placement to be handled individually. All ray residues must eventually pass a cut test. An out-of-range read, a timeout, a missing branch or a malformed output prevents successful completion.
2. `counts/verify.py` rechecks the blank trajectory by visit parity. Its geometric enumeration uses two sets of incidences per candidate anchor and an independent count by inclusion and exclusion. The optional `counts/match.cpp` compares every near coordinate with the main catalogue. Commands and counts are in [counts/README.md](counts/README.md).
3. `tools/report.py` reconstructs per-mask, branch, slope, radius and restricted-domain summaries. `tools/windows.py` independently assembles the length-five through ten maxima from the worker tables and checks the last column and its witness against the shape summaries.
4. `cycles.cpp` replays the certified roots and forms the excursion permutation. It checks the winding and bit word of every cycle. `tools/cycles.py` checks the word types against fingerprints of the phases in the cited prior work. `tools/markers.py` builds all physical words through length ten by enforcing alternating reads on repeat visits.
5. `tools/peaks.py` recovers the finite cases at risk of exceeding the analytic bounds for lengths 11 through 21 and the 31 ordinary roots needing further tests. `peaks.cpp` measures these using a prefix trie. `tools/longlaw.py` independently replays 70 long-ray placements on a sparse integer plane and measures their maximal standard matches.
6. `tools/sharp.py` combines these data, checks the endpoint inequalities and verifies the last change of maximizer. It can query the exact answer in the theorem's domain, including window lengths growing with the radius.

The full primary enumeration has **zero unresolved placements**. Its 67,766 shapes have 249,776,830 active near anchors, 3,515 individual ray prefixes and 2,192,517 branch roots. They total 251,972,862 replays and 4,056,474,277,912 updates counted through the first certified aligned block. The number of ordinary rays before subdivision is 2,192,508. Each of the 27 positive-growth branches lies in the square. Seventeen have step one, and ten lie on the same step-ten ray before subdivision.

## Independent checks

An independent verifier can start directly from the distributed archive, without rerunning the primary simulator. In a fresh copy with no `tmp` directory, restore its inputs and then follow the commands in the two audit guides.

```sh
python tools/units.py --restore tmp
python tools/reproduce.py --report --raw tmp --output restored-report
```

This uses `data/units.json.gz` for the 29 unit summaries, per-mask extrema, radial tables and window tables. It splits `data/branches.csv.gz` by group to recover all proposed ray certificates. Worker rows are normalized into one file per kind and unit, with masks in ascending order. Only the assignment of rows to worker files changes. A subsequent `--report` verifies the aggregate tables. To recompute the excursion permutations at this stage, also supply `--cycles build/cycles`. Restoring files or reaggregating answers does not validate trajectories. The checks below simulate the walks.

For a separate full census, `python tools/units.py --compare RAW` checks its summaries against the compact archive. The full driver already performs this comparison. The maintainer command `python tools/units.py --capture RAW` replaces the compact archive from a completed primary run.

[The full replay](audit/README.md) uses its own C++ implementation, first-contact snapshots, ray cover, field comparison and crossing reconstruction. It checks 29 input units from a fresh full run in `tmp` and the published geometric count tables. Every direct case is recomputed. The original direct files contain per-mask sums, counts and extrema with witnesses, so these are the quantities compared. Each branch row is compared individually. The verifier does not share the primary simulator. It does share the problem definition and checks the cut choices from the primary certificates. Optional Node.js scripts collate the logs, check the published summaries and test rejection of corrupted inputs.

[The independent length-five through ten checks](audit/WINDOWS.md) use a second observer on the independent dynamics for the entire square and its ten-residue exception. The separate [high-onset replay](audit/window-high.cpp) uses a suffix automaton and reproduces the 51 maxima and their coordinates in [peaks.csv](data/peaks.csv). For the remaining narrow and seven-cell domains the main result requires only zero-increment classification. The two full implementations and supporting calculations were developed in the same research session. They provide reproducible cross-checks and do not constitute external peer review.

## Data conventions

* Coordinates use increasing east $x$ and north $y$. The mask bit is $x+wy$ in the designated group's width $w$. Hexadecimal masks begin `0x` in the combined shape tables. The raw branch files use decimal integers. The order in `data/exceptional-branches.csv` is also the order used by `tools/witness.py` when reading the 17 short rows.
* `data/shapes.csv.gz` gives one row per normalized shape, including tight dimensions, edge components, counts of active near placements, individually handled prefixes, original rays and branches. Fields `a104` through `a6912` count branches classified by onset gain. The two finite maxima use only the replay list. `data/windows.csv.gz` adds six corresponding triples of a maximum and its anchor.
* `data/branches.csv.gz` gives one row per successful branch with the root coordinates, earliest onset `E`, aligned start `S`, ten-bit count `D`, tail displacement, lower cut `c`, gains `delay` and `extra`, crossings per cut, total strip departures `all`, and stride `k`. The upper cut is $c+4k$. The covered anchors are $(b_x,b_y)+nk(-2,-2)$, $n\ge0$. The name `extra` in this table refers to **added defects**. In the shape table it counts **individual ray predecessors**.
* `data/radius.csv` records the largest root or individual onset for each triple of stride, onset gain and base radius in the square. Stride zero marks individual cases. `data/intercepts.csv` stores $2k$ times the intercept of the relevant linear upper bound.
* `data/cycles.csv` groups the excursions by profile. `data/cyclic-words.csv` stores the two nonstandard words in least cyclic rotation. `data/spectrum.csv` records every increment until both nonstandard words saturate. `data/factor-types.csv` counts single missing words. Bit strings have leading zeroes, so treat the field as text.
* `data/results.json` summarizes each domain. `data/maxima.csv`, `data/peaks.csv`, `data/long-law.csv` and `data/sharp.json` support the simultaneous-maximum calculation. The screen kinds in `peaks.csv` are 0 for near, 1 for individual ray predecessors and 2 for the 31 screened ordinary branches.

## Manuscript

The vector figures are supplied. With Tectonic, rebuild the paper using `tectonic -X compile paper/langton.tex --outdir output/pdf`. To regenerate the figures beforehand, use `python tools/figures.py` with ReportLab installed. Fonts are the Vera faces distributed with ReportLab. The optional figure and typesetting dependencies do not enter the theorem checks. A TeX engine may need a cached bundle or a one-time download.

The anonymous manuscript is a draft for independent checking. It resolves the restricted domains in Theorem 1. The general finite-support highway conjecture remains open.
