# 十八条例外射线与连通七格极小性

本目录是 AI 辅助研究稿的 Lean 4.30.0 复核包。[数学说明](PROOF.md) 介绍范围、公式和完整排除逻辑，[核验记录](AUDIT.md) 给出测得的时间、依赖和结论边界。主要入口是 [MainExclusion.lean](MainExclusion.lean)、[MainConnected.lean](MainConnected.lean) 和 [MainTogether.lean](MainTogether.lean)。英文说明和定理索引在下方。关于准确五位缺陷的四个极值、8011 无界族和两个十位门槛，另见[补充核验](COST.md)和 [MainCost.lean](MainCost.lean)。

支撑能放入 $4\times4$ 方框、面积至多 12 的矩形，或为至多七格的四邻连通集时，任意平移都最终入轨。对每个 $r\ge5$，只有表内十八个平移类能令缺陷数随平移无界。连通域中只有 `0x1176`。任给目标缺陷数，同一个连通七格初态在同一批起点 $0,\ldots,n-1$ 上即可让所有 $r\ge5$ 的坏窗口数同时超过目标，少一格就不行。

全窗口总数的判据、阈值 13 和有限观测的局限见[观测定理](OBSERVER.md)。这个补充包可单独重放。

## 复核入口

保留仓库的目录结构，在本目录执行命令。需要 Python 3.10 或更新版本。Lean 核验使用官方 Lean 4.30.0 的 `lean`，原生计算还需要同发行版的 `leanc`。`--replay` 调用 `leanchecker`。程序不依赖原作者的编译目录、外部数据服务或第三方 Python 包。若 Lean 未在搜索路径上，在相应命令后加 `--lean` 和 `lean` 或 `lean.exe` 的完整路径。下面按需求任选，其中完整构建覆盖基础排除的两个子领域。精确费用附录另有独立命令。

~~~sh
python spotcheck.py
python verify_record.py
python check.py --mode kernel --replay
python check.py --mode connected --jobs 2 --replay
python check.py --mode catalogue --jobs 4 --replay
python check.py --mode all --jobs 4 --replay --timings times.tsv --log audit.txt
python verify_record.py --record times.tsv --log audit.txt
~~~

* **秒级复算**可用前两行。独立 Python 计算核对覆盖规模、正例和有限轨道，另一个程序比对源文件哈希。两者均不代替完整排除。
* **纯内核模式**用 `kernel`。本机含回放约 8 分钟。它证明七格正例和排除逻辑，明确保留两个有限检查前提。构建时只删去原版未使用的声明，保留必要定义及证明原文，不调用原生计算。可用 `--mode kernel --extract DIR` 查看裁剪后的全部源码。
* **完整排除**用 `connected`、`catalogue` 或 `all`。这些模式保留原版源码。大量有限计算使用 `native_decide`，需要信任 Lean 的编译器和运行时。只有从源码重建才会重做原生计算。`leanchecker --fresh` 另行回放证明体。一个工作进程实测连通核验约 91 分钟，全部模块的各进程用时之和约 17.9 小时。
* **内存**方面，重型分段的单个进程实测约占 405 MiB 工作集。串行证明和各分段的 Lean 分配限制默认是 2400 和 800 MiB，实际常驻内存还受系统和回放程序影响。建议空闲 4 GiB 时先用 `--jobs 1`，空闲 6 GiB 时可从 `--jobs 4` 起步。读者可以单独通过 `--part` 选一个分段，例如 `python check.py --part ExAllRaysPart67584`。

# Exceptional translations and the seven-cell threshold in Lean

[中文数学说明](PROOF.md) gives the precise definitions, the table of eighteen masks and a proof guide. All Lean names below are under `Langton.Exclusion`. The proofs use the original unbounded integer lattice dynamics in `../../formal`.

This directory covers every translation of each support in the following union.

* A support fitting in a 4 by 4 square.
* A support fitting in a positive integral rectangle of area at most 12.
* An edge-connected support of at most seven black cells.

For each such placement the ant eventually reads a cyclic phase of the standard 104-letter word. In these domains exactly eighteen translation classes have unbounded defect counts as the placement varies, for each window length at least five. Every placement in this union off the eighteen specified half-lines, including other offsets of listed shapes, satisfies the same explicit bound for each length. Inside the connected domain the sole class is `0x1176`. No convergence claim about an arbitrary finite initial support outside the union is used or made.

The [cost supplement](COST.md) has its own build. It proves the four simultaneous maxima for an exact five-window total of at least 8012, proves why 8011 fails and sharpens the ten-window statement in the square domain. Its standalone witnesses are collected in [MainCostWitness.lean](MainCostWitness.lean). Use `python cost_check.py --mode proofs --replay` for these smaller results and `python cost_check.py --mode all --jobs 4 --replay` for the exhaustive cost tests.

## Rebuild

Use Python 3.10 or newer and an official Lean 4.30.0 distribution containing `lean`, `leanc` and optionally `leanchecker`. No Lake package or third-party Python package is required. Keep this directory at its repository location so that the original formal sources are available. Run the examples from this directory. If needed, add `--lean /path/to/lean` or the path to `lean.exe`.

~~~sh
python spotcheck.py
python snapshots.py
python verify_record.py
python check.py --mode kernel --replay
python check.py --mode sample --replay
python check.py --mode all --list
python check.py --part ExAllRaysPart67584
python check.py --mode connected --jobs 3
python check.py --mode rays --jobs 3
python check.py --mode catalogue --jobs 4
python check.py --mode all --jobs 4 --replay --log audit.txt --timings times.tsv
python verify_record.py --record times.tsv --log audit.txt
~~~

`spotcheck.py` reads only this directory's `PROOF.md` and needs only Python. It reconstructs the placement counts by bitset unions and directly simulates the eighteen listed roots, eighteen later placements and the connected base example. Its infinite-tail check uses translated symmetric differences of finite black sets. This quick test checks the census sizes and selected examples. The `--mode all` build includes every exclusion computation. The `verify_record.py` checks compare source hashes, the standard word, numerical table and finite checkpoints. With `--log` they also compare the computed axiom sets. A second receipt file `KERNEL.tsv` covers the reduced kernel-only closure. Add `--kernel-log core.log` to check the declaration dependencies saved from `--mode kernel --log core.log`. These checks run independently of Lean. The separate modes let readers choose the statements of interest.

| Mode | Native batches | Main results |
|---|---:|---|
| `kernel` | none | All generic exclusion implications and the unconditional connected positive example in a source closure without native computation |
| `sample` | four shapes on both simulators | Core logic, pure blank and seven-cell proofs, direct and ray smoke tests |
| `six` | 20 direct batches | Unconditional connected threshold for every mass budget and window length |
| `connected` | 20 + 38 direct batches | Entry and classification through seven cells, independent of the full box census |
| `rays` | 67 ray batches | Classification of unbounded finite counts and divergence along step $(-2,-2)$ |
| `catalogue` | 67 ray and 265 fast near batches | Unconditional full classification, explicit bound, size thresholds and all integer velocities |
| `totals` | separate counters | Exact catalogue and placement counts used in the table |
| `all` | all 390 batches plus counters and smoke tests | Both entry arguments and the full base exclusion |

The connected runs also include small membership and ray tests. The full run is substantial. See [AUDIT.md](AUDIT.md) for measured times and trust boundaries. The computations do not use a classification CSV, a compiled checker supplied by the authors, or an external solver.

* `--list` regenerates the source closure and prints SHA-256 on UTF-8 source normalized to LF. It needs no Lean installation.
* `--extract DIR` writes just those sources to an empty directory. `--keep DIR` builds there and keeps the workspace. The default is an isolated temporary build. `--tmp-root DIR` selects the parent for temporary builds.
* `--part NAME` overrides the mode and verifies one batch, for example `ExNearSixPart00016`, `ExNearSevenPart00400`, `ExAllRaysPart01024` or `ExAllNearPart00512`. The decimal suffix is a zero-based list offset. Use `--mode all --list` to find all names. An individual passing batch establishes only its own Boolean statement.
* `--jobs N` controls parallel batch processes. Each is a single Lean worker. Generic proofs and aggregate proofs are sequential. The `-M` limits are configurable via `--memory` and `--worker-memory`. Start with one worker on small machines. The optional `leanchecker` process is separate. The script always selects one explicit replay target, `ExAudit`. With this Lean version a command without an explicit target can select many modules.
* `--log` records the proof dependencies. `--timings` records per-module times, exit codes and normalized source digests. Specify fresh paths when retaining earlier records.

## Three levels of checking

* The Python-only route checks independent examples, table values and source digests. It is suitable for a quick audit of the scope.
* The `kernel` mode requires only `lean` and optionally `leanchecker`. It separately compiles a reduced closure, omitting the unused dictionary size theorem in `Standard`, the old packed run in `Replay` and the old positive-family proofs in `Seven` including the import of `Tail`. Inspect the exact source slices with `--mode kernel --extract DIR`. Selected definitions and proofs are retained verbatim, and the generator rejects any use of `native_decide` in this closure. The seven-cell lower bound is unconditional. `Coverage` and `SixChecks` are explicit hypotheses of the exclusion implications at this level.
* All other builds use the original unabridged formal files. In particular the separate `connected` and `catalogue` builds supply the required finite computation proofs by `native_decide`. No imported result or run file from a previous build is necessary. The `all` mode combines both and includes the simultaneous connected threshold.

Wall time is hardware-dependent. This machine needed 465.33 seconds for the pure build with replay, 5435.92 for the connected build with replay and approximately 17.9 aggregate process-hours for the full suite before replay. A single direct or ray batch can be much cheaper. In the bulk runs the operating system reported roughly 405 MiB working set for each single Lean worker. The default allocation limits are 2400 MiB for sequential Lean proofs and 800 MiB for each parallel batch worker. They are tool limits, not guarantees about resident memory. Allow space for the OS and for the optional separate replay. A conservative starting point is one worker with 4 GiB free or four workers with 6 GiB free.

## Statement index

Theorems on actual tapes quantify over the entire infinite plane. `Domain` describes the support union, `AtMost` counts its distinct black sites and `Equivalent` is equality up to translation of the support. `Unbounded s r` says that for every bound there are a translation and a finite range of starting indices with strictly more defects. In `Motif.defects s r n` the last argument counts window starts.

| File | Names | What can be read directly |
|---|---|---|
| `ExConditional.lean`, `MainKernel.lean` | `Coverage.exclusion`, `Coverage.necessary`, `SixChecks.sharp`, `uniform_seven` | Pure implications from precisely stated Boolean computations. A single connected seven-cell placement and a common range of window starts work for all lengths from five, without any finite-test premise. |
| `MainTogether.lean` | `verifiedSix`, `simultaneous_connected` | With those finite checks discharged, that simultaneous property holds at budget $m$ exactly when $m\ge7$. |
| `ExSix.lean` | `six`, `sharp_connected` | All connected supports through six enter and are uniformly bounded. Arbitrarily large counts among connected supports of size at most $m$ are possible iff $m\ge7$ and $r\ge5$. |
| `ExSeven.lean`, `MainConnected.lean` | `seven_connected`, `connected_classification` | The only exceptional connected class through size seven is the translate of mask `0x1176`. The input list need not be sorted or duplicate-free. |
| `MainRays.lean` | `finite_classification`, `far_reduction`, `distant_iff`, `tends_iff` | Theorems that can be proved before simulating all near placements. A single placement with an infinite count would matter to full unboundedness. |
| `MainExclusion.lean` | `verified`, `all_enter`, `classification`, `catalogue_iff` | Successful coverage and the full iff, without an entry hypothesis. |
| `MainExclusion.lean` | `high_unique`, `off_tails` | Any count exceeding $400020\max(1,r-20)$ determines a unique exceptional row and nonnegative offset. |
| `MainExclusion.lean` | `sharp_side`, `sharp_area`, `sharp_square_mass`, `area_minimizers`, `mass_minimizers` | Side 4, area 12 and mass 5 in the square, with both minimizing pairs. |
| `ExReport.lean`, `ExValues.lean` | `arithmetic`, `report_values`, `short_values`, `deep_values` | The table in the proof guide and exact first entry, five- and ten-window totals along each flagged half-line. |
| `MainExclusion.lean`, `ExProgression.lean` | `direction_iff`, `divergence_iff`, `zero_step`, `alternation`, `unit_values`, `unit_odd` | Arbitrary integer steps. A positive odd diagonal stride can give unbounded values while every other term remains bounded. |
| `ExSpace.lean`, `MainExclusion.lean` | `Flagged.spatial`, `spatial_iff`, `radius_iff`, `spatial_sharp` | Sharp distance bounds on each exceptional placement. Every initial black site satisfies $2N_r\ge\Vert q\Vert_\infty+425$ and $4N_r\ge\Vert q\Vert_1+880$ for $r\ge5$. Mask `0x453A` attains both at $r=5$. |
| `ExParity.lean`, `MainExclusion.lean` | `congruent_iff`, `hitTest_iff`, `unbounded_test`, `divergence_test`, `spatial_test` | Finite Boolean tests for unboundedness, divergence and sufficiently distant placements. No orbit search is needed to evaluate these tests. |

For example, in a retained catalogue build the following Lean expressions return `true`, `false`, `true` and `false`, respectively. The step $(-1,-1)$ meets the ray on even indices. With step $(-2,-2)$, moving the initial anchor by $(-1,-1)$ changes the congruence class.

~~~lean
import MainExclusion
open Langton.Exclusion
#eval unboundedTest  (decoded 0x1176) (-150,-123) (-1,-1) 5
#eval divergenceTest (decoded 0x1176) (-150,-123) (-1,-1) 5
#eval divergenceTest (decoded 0x1176) (-150,-123) (-2,-2) 5
#eval divergenceTest (decoded 0x1176) (-151,-124) (-2,-2) 5
~~~

## Where the calculations occur

1. `ExWhiteSpec`, `ExWhiteCheck`, `ExWhitePath` verify the blank prefix, its infinite continuation and first-contact geometry. `ExBandLedger`, `ExBandCheck`, `ExBandWitness` give an independent kernel proof of the connected positive family by copying a strip. `snapshots.py` recreates the checkpoint values with a Python set. The fixed Lean sources check every transition.
2. `ExKernel`, `ExRayKernel`, `ExBoxKernel`, `ExFastKernel` and `ExFullKernel` are the executable definitions. The build emits C from these Lean files and links it with `leanc` for speed. No handwritten C enters the proofs. `mark.py` generates `ExPump.lean` by instantiating the existing splicing argument with a 20-bit observer. It retains the original head and tape semantics.
3. `ExBridge`, `ExTerminal`, `ExNear`, `ExTrace`, `ExRays`, `ExWindows` and `ExFast*` connect successful checks to infinite trajectories. A rolling signature selects candidate stopping times. A forward-invariant 22-ray profile checks the infinite future.
4. `ExCoverage`, `ExShapes`, `ExBoxes`, `ExAbstract` show why the generated finite domains cover every permitted placement. `ExSpecial`, `ExLogic`, `ExDomain`, `ExSizes`, `ExLines`, `ExIdentity`, `ExDirection`, `ExProgression`, `ExSpace` and `ExParity` handle combinatorial and geometric consequences.
5. `parts.py` selects offsets only. The generated Lean statements refer to the actual lists defined in Lean. Aggregate statements check exact recombination for short partitions. For the largest partition they apply `List.take_append_drop` at every seam and check that the final remainder is empty. A missing or misplaced interior shard therefore breaks the proof.

The general proofs use ordinary kernel declarations. Large finite Boolean runs use Lean's `native_decide`, whose compiler and runtime remain in the trust base. The fresh replay checks theorem bodies and imports, including the use of native results. Rebuilding from source is the operation that actually reruns those computations.
