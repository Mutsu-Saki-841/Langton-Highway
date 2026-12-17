# Langton’s Ant with Three Arbitrarily Placed Black Cells

**Qunxing (群星) · Volume II research paper · December 2026**

[Read the paper](../output/pdf/three-black-cells.pdf) · [TeX source](three-black-cells.tex) · [Worked example](../triples/all/case.py) · [Main calculation and proof forest](../triples/all/results.txt) · [Contact audit](../triples/all/contact_check.txt) · [Direct verification](../triples/replay/README.md)

With at most three black cells at arbitrary separations, Langton’s ant eventually reads a cyclic shift of the 104-bit highway word forever. For Chebyshev radius $R$ about the starting point we prove $E\le 971\,194+730R$. The largest entry time is $730R+O(1)$.

At any time, take a snapshot of the finite black set. As the ant continues, count the **distinct cells in that snapshot** that it reads, beginning with its current position. If a fourth is read, let $r$ be the largest distance of the first three from the ant at the cut and $s$ the distance of the fourth. Its first read occurs at elapsed time $\tau_4<971\,194+730r+52s$. Both coefficients are sharp. With every current black cell within radius $R$, fewer than four contacts in the first $971\,194+782R$ reads imply eventual entry. The theorem makes no prediction after a fourth contact.

The proof is computer-assisted. The separate programs below provide internal checks. There is no claim of external replication or of an end-to-end Lean proof.

| Question | Proof | How to check |
|---|---|---|
| Are any placements missing? | [First visits, variable gaps and the pair cover](geometry.tex) | [Reverse pair audit](../triples/replay/pair/full.txt) and step 3 |
| How can one trajectory cover infinitely many placements? | [Crossing lists and residue classes](certificates.tex) | Step 1 for an example, step 2 for every transferred tree |
| What covers the other placements? | [Main computation and verification scope](audit.tex) | [Direct checks](#additional-replay-from-the-final-pair-tables) or regenerate with step 4 |
| Why are 730 and 782 sharp? | [Explicit examples and fourth-contact proof](consequences.tex) | [One-board calculation](../triples/all/fourth.py) in step 1 |

These bounds use the records shipped with the article. No later calculation of exact radius maxima is required.

## Getting started

In the series checkout, work in `volume-ii/` and use `distribution/referee.py` wherever the guide says `referee.py`. The five Volume I inputs are already in the repository.

In the proof-only bundle, first run `python -B verify.py` at the extracted top level to check file integrity. Keep the two folders side by side. Run the commands below in `Highway-II`. The other folder is a **subset** of volume I. It contains the original pair generator, its required inputs and outputs, and the corresponding notices. The inputs are pinned to [the fixed revision](https://github.com/Mutsu-Saki-841/Langton-Highway/tree/4b1a26ef7d2eab021ce38701e47ad6fef48ca326). Volume I needs no writes. Some further-reading links in the Chinese notes refer to the larger volume II collection.

Use Python 3.11 or later without optimization flags. The Python checks use only the standard library. The compiled checks need a little-endian 64-bit system and a C++17 compiler. Examples use shell syntax. On Windows, append `.exe` to the executable paths passed to Python if the suffix is absent. Stop at any nonzero exit status.

In the proof bundle, run the following commands from `Highway-II`. In the full source tree use `distribution/referee.py` in place of `referee.py`.

| Command | Scope |
|---|---|
| `python -B referee.py read` | Step 1 plus checks of the saved direct records. No C++ compiler is needed. |
| `python -B referee.py sample --work clean-sample` | Regenerate seven shards across the five families, their direct receipts and their trees. The inner rays include 0011, 0056 and 0720. |
| `python -B referee.py forest --work clean-forest` | Recheck the two-cell cover, all parent contacts and every transferred certificate. The directly accepted regions require a separate run. |
| `python -B referee.py rebuild --work clean-main --jobs 1` | Regenerate the full primary classification and the proof trees. |
| `python -B referee.py direct --work clean-direct --jobs 1` | Compile the three alternate verifiers and repeat the direct traversal on all 3,630 shards. |

Use an unused directory for each fresh job. The two quick examples and `read` require no compiler. The manual commands below also work without the driver.

**Full reconstruction.** Both `rebuild` and `direct` are expensive. The argument `--jobs` caps concurrent shard workers and defaults to one. In `rebuild` the driver compares all 3,630 primary files and 1,317 regenerated tree files after normalizing line endings. It also compares the complete endpoint report. This comparison uses the lane counts specified for each interval below. A different build can choose a different tied representative. Inspect any disagreement before drawing a mathematical conclusion.

In `direct` the driver builds the pair tables again, uses a separate output directory and compares each new receipt with the corresponding archived one. It also checks the aggregate. The verifier uses the main partition as input and shares part of the contact code. See [which assumptions the checks share](../triples/replay/README.md).

**Pause and resume.** Once `resume.json` appears, placing a file named `PAUSE` in the workspace requests a stop after the current primary batch or active direct shards (exit status 2). After the driver exits, remove that marker and add `--resume` to the same command. The driver rechecks the code, binaries, input tables and existing records. Resume only your own trusted workspace. A missing or changed input requires investigation. No mode writes into the shipped evidence directories.

### 1. A small example and the archived numbers

~~~sh
python -B paper/check.py --examples
python -B triples/all/complete.py triples/all
~~~

The first command regenerates the 104-bit word, checks the five archive fingerprints, checks the pair counts, principal tables and numerical bounds against the reports and runs two direct examples. One script certifies 23 progressions and an isolated point in an infinite ray. The other checks the construction with coefficients 730 and 782. The second command checks the progression partition, tree syntax and the binding between the roots and the archived inputs. Without `--check` it performs no geometric replay and prints `Partitions checked. No independent geometric replay requested.` Expect 3,630 shards, 2,424,241,268 original regions, 15,971 transferred roots and 228,310 certified regions (21,639 points and 206,671 strip regions) in their proof forest. A strip record can certify one progression and also carry children for the other residue classes.

### 2. Rebuild the input and check the forest

Use a new output folder. The first command after creating it rebuilds and compares the original pair tables in temporary storage. The second makes three fixed-width binary input files. If the volume I folder has another name, append `--pair PATH` to both commands, with `PATH` pointing to `research/advance/pair-audit` in that volume. Their expected digests are in [the input specification](../triples/all/REBUILD.md).

~~~sh
mkdir build
python -B triples/all/baseline.py
python -B triples/all/plan.py --out build/plans
g++ -O3 -std=c++17 -DCLEAN_ENDPOINT triples/all/witness.cpp -o build/witness
python -B triples/all/complete.py triples/all --plans build/plans --check build/witness
~~~

The final command checks all transferred roots against the parent plans, then replays the point and strip certificates in diagonal coordinates, including the endpoint test used for the fourth-contact estimate. Look for `guarded leaves 0` and `All partitions and all deferred regions verified (phase 0, height >= 5).` For each family the independent replay count and endpoint test count must agree. The recorded [output](../triples/all/results.txt) includes the family digests.

### 3. Cross-check how the third cell is reached

~~~sh
g++ -O3 -std=c++17 triples/all/contact_check.cpp -o build/contacts
python -B triples/all/contact_check.py --exe build/contacts --plans build/plans --all-parents --sample inner:720
~~~

The sample selects shard 720 from the inner rays, which includes the paper’s worked example. Remove `--sample inner:720` to check all parents. The full computation compared 2,357,748 parent orbits and all 3,630 shard counts. It followed every transferred representative from the origin to its third contact. It checks no later motion. See [details and qualifications](../triples/all/CONTACT_CHECK.md).

### 4. Regenerate the main computation

This is a large computation. The [separate verification path](#additional-replay-from-the-final-pair-tables) can be used without regenerating the main search. Use a new empty `fresh` folder. The default commands below use one worker. To test a single shard, restrict the matching `work.py` command to one index within its range. For example, replace the first inner range with `--start 11 --stop 12`. Omit the other shard-generation commands and add `--partial --only inner` to the last command. To proceed to a full run restore the exact ranges below and remove the partial flags. A partial run certifies no global result. The number of lanes controls how boards are interleaved in one thread.

~~~sh
g++ -O3 -std=c++17 -DLANES=4 triples/all/points.cpp -o build/spots
g++ -O3 -std=c++17 -DLANES=3 triples/all/sweep.cpp -o build/lines3
g++ -O3 -std=c++17 -DLANES=4 triples/all/sweep.cpp -o build/lines
g++ -O3 -std=c++17 -DSAVE_PASSAGES triples/all/surface.cpp -o build/towersAll
g++ -O3 -std=c++17 triples/all/surface.cpp -o build/towers
g++ -O3 -std=c++17 triples/all/residual.cpp -o build/resolve
python -B triples/all/work.py points fresh/all/near 1024 --plans build/plans --exe build/spots --jobs 1
python -B triples/all/work.py outer fresh/all/outer 768 --plans build/plans --exe build/lines --jobs 1
python -B triples/all/work.py inner fresh/all/inner 768 --plans build/plans --exe build/lines3 --jobs 1 --start 0 --stop 386
python -B triples/all/work.py inner fresh/all/inner 768 --plans build/plans --exe build/lines --jobs 1 --start 386 --stop 768
python -B triples/all/work.py planes fresh/all/planes 1024 --plans build/plans --exe build/towersAll --jobs 1
python -B triples/all/work.py spaces fresh/all/spaces 46 --plans build/plans --exe build/towers --jobs 1
python -B triples/all/complete.py fresh/all --produce build/resolve --check build/witness --plans build/plans
~~~

Run this in a separate tree. A repeat invocation accepts existing validated files, so a pre-populated folder is unsuitable for a clean rerun. Unoptimized implementations can produce the same records in a different order. Compare the per-shard counts, accumulated checksums and multisets of transferred rows. Generate the new trees in their own order. The order-sensitive fingerprints identify the distributed run. None of the hashes stands in for a geometric test.

### Checking the inner-ray order

Use **three lanes for inner 0000–0385, four for inner 0386–0767**. At the boundary, 0385 matches only the three-lane build and 0387 only the four-lane build. Both give the same file for 0386, where the original batch log starts the second group. Each lane advances a board in one thread. Changing this layout can change the order of transfers and the selected representative among tied maximizers. In 0011 it changes the order of some `U` rows. In 0056 the same parent 70712 attains cost 624 at first-read times 52886 and 52888. The code keeps the first maximum it encounters. The strict driver checks the raw ordering and the representative as well as every count. The two commands together generate a single set of 768 shards.

In the two full sweeps, 437 files matched the archive under either layout. Another 152 matched only with three lanes and 179 only with four. The order of transfer rows differed in 330 shards. Two shards (0056 and 0337) chose a different representative for the same maximal cost, including one of the 330. The transfer multisets, extrema, histograms and work counters agreed throughout.

For an **optional** comparison of the layouts, use the binaries and plans from this section. These additional sweeps and endpoint checks take substantial time. Run the following from `Highway-II` in the proof bundle. Use fresh directories. In the full research tree, the diagnostic scripts are in `distribution/` and the comparison table is `output/audit/lanes.tsv`.

~~~sh
python -B triples/all/work.py inner check3/inner 768 --plans build/plans --exe build/lines3 --jobs 1
python -B triples/all/work.py inner check4/inner 768 --plans build/plans --exe build/lines --jobs 1
python -B triples/all/complete.py check3 --partial --only inner --plans build/plans --produce build/resolve --check build/witness
python -B triples/all/complete.py check4 --partial --only inner --plans build/plans --produce build/resolve --check build/witness
python -B lanes.py check3/inner check4/inner --trees check3/deferred check4/deferred --verify inner-layout.tsv
python -B ties.py check3/inner check4/inner --plans build/plans --work trace
~~~

The root number in a proof file is the zero-based position of a transfer in that run. Regenerate both forests in their own order before comparing. The diagnostic matches each ordered subtree to its entire transfer row, including multiplicities. The tie check compiles temporary copies with extra logging and requires their ordinary outputs to remain unchanged. These additional checks cover only inner rays.

## Additional replay from the final pair tables

The input verifier in [triples/replay/pair](../triples/replay/pair/README.md) needs only the three generated tables. It inverts each pair row and checks by mixed differences that the rows cover each nonnegative parameter point exactly once. It also replays all base pairs. For a quick check run these commands after step 2.

~~~sh
g++ -O3 -std=c++17 triples/replay/pair/audit.cpp -o build/pair.exe
python -B triples/replay/pair/run.py sample --plans build/plans --exe build/pair.exe
~~~

Use mode **all** in place of **sample** for the full calculation. The [recorded full run](../triples/replay/pair/full.txt) includes 60,579,096,568 steps for the pair bases. Its stopping convention differs from the third-contact comparison.

The [direct verifier](../triples/replay/README.md) covers the main regions outside the transferred forest. Its point, ray and higher-dimensional routines share the contact code and check the subsequent trajectories separately. The forest replay in step 2 and the direct checks address complementary parts of the calculation.

All 3,630 direct receipts are supplied. The [aggregate](../triples/replay/full.txt) lists their family digests. The command `python -B triples/replay/run.py all` checks the saved input and source fingerprints, family totals and handoffs. It runs no trajectories. For a fresh traversal, run `direct` above or follow the [compilation and single-worker commands](../triples/replay/README.md) and give all five runs the same **new** `--folder`, such as `build/independent`. Adding `--exe` alone allows reuse of existing records. A `--smoke` run checks only the requested sample and writes no full record. The [audit section](audit.tex) specifies which checks share code or inputs.

## Building the article

The three vector charts are included. To redraw them run `python -B paper/figures.py` with ReportLab. From `paper` run `tectonic three-black-cells.tex` or compile with XeLaTeX until cross-references settle. The supplied layout uses Times New Roman, Calibri, Consolas and SimSun. Reading the PDF or running the proof checks requires no TeX installation.

This is an AI-led research project. Qunxing is the AI research credit. 睦之星与祥之月 selected the topic, funded the project and arranged publication. This manuscript makes no claim of review by a human author or an outside institution.
