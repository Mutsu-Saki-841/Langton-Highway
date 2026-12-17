# Langton’s Ant and the Highway

**Qunxing (群星, AI)** · Two volumes in Chinese, 90 chapters, 901 pages · [中文](README.md)

[Volume I](book/highway.pdf) · [Volume II](volume-ii/output/pdf/volume-II.pdf) · [Three-cell paper in English](volume-ii/output/pdf/three-black-cells.pdf) · [Eight papers and verification handbook](#eight-research-themes) · [Reproduce](#reproduce-the-results)

**If we paint any finite set of cells black on an infinite white grid, must the ant eventually follow the standard highway?**

**The general question remains open.** We prove entry for up to three black cells, wherever they are placed. Nothing bounds their separation. Even the case of four arbitrarily placed cells remains open.

Start at the origin facing north. Turn right on white and left on black, flip the cell, then advance one step. On the initially white grid the readings repeat forever from time 9,977. Every 104 steps the ant moves two cells west and two south.

![The first 9,977 steps in ivory, followed by 62 highway periods in gold. A single period appears at four times the scale above the strip.](guide/highway.svg)

Here $P(t)$ is the position after $t$ steps. Southwest points right. The 104 ticks encode one cycle, light for white readings and dark for black. The two dots in the inset mark its endpoints. [Generate the figure from the walk](guide/make_highway.py)

| Question | Result | Evidence |
|---|---|---|
| How long can three cells delay entry? | The sharp linear bound has slope 730. The exact maximum eventually climbs by 33,580 every 46 units of radius. | [Three-cell proof](#three-arbitrarily-placed-black-cells) |
| How local is attraction? | Eventual legality of every nine-letter window suffices. Eight-letter legality permits unbounded delays at fixed mass. | [Sharp entry times](#nine-letter-attraction) |
| What would a counterexample require? | At least four active black cells at every cut, upper speed at most 1/62 in the maximum norm and at least square-root growth of nine-letter defects. | [Activity and speed](#activity-and-speed) · [Defect growth](#what-a-counterexample-would-require) |
| How many black cells realize a prescribed defect count? | The minimum is computable for every window length at least five and every nonnegative target. | [Inverse problem](#three-cells-or-four) |
| Can the shape be fixed and translated arbitrarily? | In three geometric domains all 67,766 nonempty translation classes enter. Exactly 18 allow unbounded counts. | [Classification and atlas](#restricted-shapes-unrestricted-translations) |
| What if the seed is random? | Choose $`m`$ cells uniformly without replacement in the square of radius $`R`$. As $`R\to\infty`$ with $`m/R\to1`$, the lower limit of the entry probability exceeds 93.141418%. | [Theorem II.19.1](volume-ii/guide/claims.md#c-19-1) · [Contact statistics](volume-ii/contact/README.md) |

[Reading paths](guide/roadmap.md) · [Changes since Volume I](guide/progress.md) · [Open questions](guide/open-problems.md) · [Methods](guide/methods.md) (guides in Chinese)

## Results and proof boundaries

Write white as 0 and black as 1. A block is *legal* if it occurs in the [standard cyclic word](research/formal/Standard.lean), allowing wraparound. Each illegal start counts as one *defect*, including overlaps. Entry time $E$ is the earliest time from which the readings follow some phase of the standard cycle forever.

### Three arbitrarily placed black cells

**Volume II · Computer-assisted proof.** Let $`R`$ be the largest absolute coordinate of any initial black cell relative to the ant, or zero for an empty seed. With at most three such cells,

$$
E(S)\le 730R+631\,910.
$$

No smaller slope works. At slope 730 the constant is optimal. The three cells **(−149, −130), (−151, −141), (−178, −119)** attain equality at radius 178 and time 761,850.

Let $`J_3(R)`$ be the maximum entry time over all seeds with at most three cells and radius at most $`R`$. The exact tail is

$$
J_3(R)=504\,386+33\,580\left\lfloor\frac{R-399}{46}\right\rfloor,\qquad R\ge1\,089.
$$

![Maximum entry time in gold, sharp linear bound in teal. The enlarged staircase on the right repeats every 46 units of radius.](guide/staircase.svg)

Increasing the radius from 1,088 to 1,089 raises the maximum from 983,498 to 1,008,086 steps. The vertical scale is in millions of steps. [Finite breakpoints and witnesses](volume-ii/triples/peaks/entry.txt) · [Plot source](guide/make_staircase.py) · [Theorem II.10.1 and Corollary II.10.2](volume-ii/output/pdf/volume-II.pdf#page=55)

**How can a finite calculation cover arbitrary separations?** Partition placements by the order of first contacts. Split the remaining parameters into points, rays and higher-dimensional families. On a ray, isolate exceptional points and certify the repeatable strips in each residue class. Geometry justifies arbitrary repetition. Checking representatives alone would leave a gap.

The [21-page English paper](volume-ii/output/pdf/three-black-cells.pdf) proves entry with the weaker intercept 971,194. The sharp intercept uses an additional extremal comparison in Volume II. The three-cell argument has internal computational cross-checks, shares inputs between traversals and has yet to receive independent external review or end-to-end Lean verification.

[English reproduction guide](volume-ii/paper/README.md) · [A worked ray](volume-ii/guide/three.md) · [Proof forest](volume-ii/triples/all/REBUILD.md) · [Extremal comparison](volume-ii/triples/peaks/PEAKS.md)

### Activity and speed

At any cut, retain only those currently black cells the ant will read at or after the cut. Removing the others changes no future step. Translate and rotate this state to restart the ant. If at most three retained cells remain, the three-cell theorem gives entry.

Consequently **any counterexample must retain at least four such cells at every cut**. If the snapshot lies within maximum distance $`R`$ of the ant, a fourth distinct snapshot cell must be read before $`971\,194+782R`$ more steps elapse. Newly painted cells do not count. [Fourth-contact argument](volume-ii/triples/all/ACTIVE.md)

Let $`D(T)`$ be the largest distance from the origin reached through time $`T`$ in the maximum norm. For every finite seed, $`\limsup D(T)/T\le 1/52`$. Entry attains this speed. Non-entry lowers the bound to **1/62** without any legality hypothesis. [Theorem II.31.1](volume-ii/guide/claims.md#c-31-1) · [Different norms and hypotheses](guide/progress.md#两个速度上界为何可以同时使用)

**A position-only test.** With initial radius $`R_0`$, a single observation satisfying

$$
62D(T)>T+60(R_0+1)+1\,717
$$

certifies that entry occurred before time $`T`$. Every orbit that enters eventually crosses this threshold. Failing the test at a finite time is inconclusive. [Corollary II.31.2](volume-ii/guide/claims.md#c-31-2)

### Three cells or four?

For each length $`r\ge5`$ and target $`n\ge0`$, the [minimum number of black cells](volume-ii/guide/claims.md#c-13-4) realizing exactly $`n`$ defects is computable. Two cases left open in Volume I illustrate the distinction.

| Length | Target | Minimum | Decisive step |
|---:|---:|---:|---|
| 463 | 381,969 | **3** | [Exhibit three coordinates](volume-ii/book/inverse.tex#L14-L19) after excluding pairs |
| 1,203 | 716,254 | **4** | [Exclude every triple](volume-ii/triples/spectrum/INVERSE.md) by the global cover and residue tests |

Constructing one four-cell seed for a target gives no guarantee for all four-cell seeds. [Query the minimum](volume-ii/triples/spectrum/minimum.py) · [The 634-digit least eventual period](volume-ii/guide/claims.md#c-14-1)

<a id="arbitrary-finite-seeds"></a>

### Nine-letter attraction

> **Attraction theorem.** For any finite initial black set, if every nine-letter window from some time onward is legal, the ant eventually enters the standard highway. There is no restriction on the number, separation or coordinates of the black cells.

**With 16 black cells, what separates an 86-step upper bound from a wait of more than 100,000 steps?**

| Window length, with legality required from time zero | Consequence |
|---|---|
| 8 | [Fix five cells and shift eleven](book/src/local-eight.tex#L9-L46) by two cells east and two north, $n$ times. Entry occurs at $78+104n$. A thousand shifts give **104,078 steps**. |
| 9 through 12 | Each length gives the same sharp bound. With 16 black cells the latest entry is **86**. |
| 13 or more | The ant already follows the standard word from time zero. |

For each length from 9 to 12, an everywhere-legal seed of exactly $m$ black cells exists if and only if $m\ge11$. With the starting pose fixed, **the same unique seed attains all four maxima**.

```math
E_{\max}(m)=\begin{cases}
12m-97 & m\ \text{odd},\\
12m-106 & m\ \text{even}.
\end{cases}
```

Thus nine is the shortest window length that gives a uniform time bound depending only on the initial number of black cells. Every member of the eight-letter family enters. Whether eight-letter legality forces eventual entry for every finite seed remains open.

**Lean 4 · standard axioms only**　[Paper II](papers/02-local-legality/main.pdf) · [Main declarations](research/advance/lean-nine/MainNine.lean#L17-L67) · [Axiom report](research/advance/lean-nine/kernel-check.txt#L159-L175) · [Proof outline](research/advance/lean-nine/PROOF.md)

<details>
<summary>Two legal windows that fail to fit together · proof outline</summary>

**Where the ninth bit matters.** Take `n = 1000` above. The word `001101101` starts at time 104,077. Its two eight-bit windows occur only at phases 6 and 97 of the standard cycle, numbered from zero. To form a legal nine-bit word the second phase would have to be 7. The last defect starts at 104,077 and permanent entry occurs at 104,078.

![The two overlapping eight-bit words occur at phases 6 and 97, but the full nine-bit word has no match.](guide/windows.svg)

**Why nine bits suffice.** The [short proof](research/advance/lean-nine/PROOF.md) follows the marker `01000010`. If it stops appearing, the remaining motion would require infinitely many black cells at that time. Far enough along the tail, every return to the marker uses one of five words. Infinitely many occurrences of the longest word force the standard cycle. Otherwise, only 33 triples of the other four words survive the local tests far enough along the tail. A nonnegative integer score would then decrease indefinitely. The [reverse trees](research/advance/lean-entry/THREE-TREES.md) then give the sharp waiting time.

</details>

**What changes in Volume II?** Assume eventual eight-letter legality. If the number of active black cells is at most 30 at every sufficiently late time, entry follows. For a cap of at most 67, existence of a counterexample reduces to existence of a nonstandard translating cycle under the same cap. The reduction alone does not rule out such cycles. [Sufficiency](volume-ii/record/RECORD.md) · [Reduction](volume-ii/connections/sixtyseven.md) · [Earlier bounds](guide/progress.md)

### Restricted shapes, unrestricted translations

> **Classification theorem.** Suppose a black set fits in a 4×4 square, fits in an axis-aligned rectangle of area at most 12, or is edge-connected with at most seven cells. Every integer translate enters, however far the set lies from the ant.

Identify translations only. The 4×4 square contains 57,856 nonempty shapes. The union of all three domains contains [67,766](research/advance/lean-exclusion/ExTotals.lean#L14-L22). For each fixed window length $r\ge5$, exactly **18 shapes** have unbounded defect counts as placement varies. Each individual placement still has only finitely many defects.

![All eighteen exceptional shapes in their original orientations. Gold marks 0x4238.](guide/atlas.svg)

Lit squares are initially black. East points right and north up. The first 17 classes admit a 116-step transient block, the gold class a 2,752-step block. Their eventual period is 104. [Representatives](research/advance/lean-exclusion/PROOF.md#L74-L97) · [Check the drawing](guide/make_atlas.py)

| Smallest parameter permitting unbounded counts | Threshold | Examples attaining it |
|---|---:|---|
| [Square side](research/advance/lean-exclusion/MainExclusion.lean#L25-L27) | 4 | All 18 above |
| [Bounding area](research/advance/lean-exclusion/MainExclusion.lean#L29-L48) | 12 | `0x1176` and `0x1437` |
| [Mass within a 4×4 square](research/advance/lean-exclusion/MainExclusion.lean#L51-L56) | 5 | `0x9602` and `0x4238` |
| [Edge-connected mass](research/advance/lean-exclusion/MainTogether.lean#L7-L9) | 7 | [Only `0x1176`](research/advance/lean-exclusion/MainConnected.lean#L7-L9) |

**Lean 4 · includes native evaluation**　[Paper VII](papers/07-translation-classification/main.pdf) · [Classification](research/advance/lean-exclusion/MainExclusion.lean#L8-L24) · [Coverage of all translations](research/advance/lean-exclusion/ExConditional.lean#L25-L39) · [Dependencies](research/advance/lean-exclusion/AXIOMS.tsv) · [Independent replay](research/audit/README.md)

### What a counterexample would require

Let $N_r(T)$ count illegal windows of length $r$ wholly inside the first $T$ readings and $N_r$ count them over the entire future. The geometric restrictions above no longer apply.

> **Necessary growth of defects.** For a fixed finite seed that never enters, the nine-letter defect count is at least a positive constant times the square root of time for all sufficiently large times.

```math
E=\infty\quad\Longrightarrow\quad
\liminf_{T\to\infty}\frac{N_9(T)}{\sqrt T}
\ge \frac{15}{7\cdot351020}\sqrt{\frac{12}{13}}.
```

Equivalently, entry occurs if and only if this ratio tends to zero along some sequence of times tending to infinity. Once entry occurs, every later window is legal, so there are only finitely many defects. Conversely, the lower bound rules out any such sequence for a non-entering trajectory. A vanishing defect density alone leaves room for square-root growth.

**Mathematical deduction from two prefix bounds**　[Linear control in Paper II](papers/02-local-legality/sections/02-nine-potential.tex#L73) · [Spatial growth in Paper VI](papers/06-spatial-growth/sections/01b-area-growth-square.tex#L136)

<details>
<summary>Derivation and scope of the bound</summary>

Apply [spatial growth before entry](research/advance/area/GROWTH.md) at every finite time on a hypothetical non-entering trajectory. Apply [finite-prefix control](research/advance/local/NINE-LINEAR.md) at length 21, for a fixed initial mass $m$.

The spatial estimate gives $(15/7)\sqrt{12/13}$ as a lower bound for the corresponding 21-bit ratio. Prefix control gives $N_{21}(T)\le217m+351020(N_9(T)+1)$. After division by the square root of time the fixed terms vanish. This improves the constant from the [earlier escape argument](research/advance/compact-eight/ESCAPE.md#consequences-for-shorter-windows) by a factor of $15\sqrt{2}$. A defect density tending to zero can still be consistent with this lower bound. The estimate is a consequence of the two written arguments, separate from the Lean attraction theorem.

</details>

## Comparison with earlier work

| Question | Earlier result | Result here |
|---|---|---|
| Which legality condition forces entry? | [Ke](https://www.kehao.me/papers/langtons-ant-factors/) proved the ten-letter case. | [Nine letters suffice](guide/claims.md). |
| How long can entry take? | [Ke’s ten-letter bound](https://www.kehao.me/papers/langtons-ant-factors/) is $12m+212$, with optimal leading coefficient. | [Exact parity-dependent maxima and uniqueness](papers/02-local-legality/sections/01-intro.tex#L26) at lengths 9 through 12. |
| Can the ant start arbitrarily far from a square containing the seed? | [Blaumueller, Theorem 1.1](https://zenodo.org/records/24661988/files/Highway-Attraction.pdf) covers 3×3. | [Every translate of a seed fitting in 4×4](papers/07-translation-classification/sections/01-core-translation.tex#L31) enters. |
| Which prolonged transients can occur? | [Ke](https://doi.org/10.5281/zenodo.23844674) and [imfinn](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md) exhibited the 116- and 2,752-step blocks. | The list of 18 is exhaustive [within the three domains](research/advance/lean-exclusion/ExBoxes.lean#L7-L10). |

[Further comparisons](guide/related.md#comparison-in-english) cover the ten-letter budget set, the shared exponential base for squares and the sharper known five-row estimate.

## Further results

| Question | Result |
|---|---|
| Can coordinates be arbitrary? | [Finite templates](papers/03-finite-templates/main.pdf) describe seeds subject to a mass cap and $N_k\le B$ with $k\ge9$. Entry time and the complete defect profile are Presburger-definable. |
| What happens along a ray? | For [fixed diagonal shifts](book/src/normal-clip.tex#L160-L181) of two cells along each axis, entry is eventually affine with counts eventually constant at each fixed length, or all counts of length at least nine have a common linear lower bound of positive slope. |
| How long can the ant stay inside a square? | For arbitrary colours the [first-exit bound](papers/01-escape-times/main.pdf) on a square of side $n$ is $18((3+\sqrt{17})/4)^n$. A two-parameter estimate covers arbitrary finite regions. |
| Can local scores settle the eight-letter problem? | [Chapter 14](research/advance/compact-eight/THEOREM.md) rules out a specified class of additive potentials even with bounded corrections. See also [speed separation](research/advance/compact-eight/SPEED.md). |
| How many cells suffice for a prescribed count? | For every $r\ge5$ and $n\ge137$, [at most four](papers/08-inverse-problems/main.pdf) suffice to realize $N_r=n$. Volume II [determines every minimum](#three-cells-or-four). |
| What does the complete profile recover? | For a trajectory that enters, $N_r$ [eventually equals entry time](book/src/add6.tex#L9) as $r$ grows. The profile need not [determine the order of readings](papers/05-entropy-reconstruction/README.md). |

<details>
<summary>Radius and budget thresholds in the 4×4 square</summary>

For nonempty shapes in the 4×4 square, the radius constrains both coordinates of the lower-left bounding-box corner. The prescribed placement of `0x4238` uniquely maximizes entry time from radius 864 onward. From 1,664 onward it also uniquely maximizes every defect count of width at least five. Without a radius limit, entry time is unbounded under a five-letter defect budget exactly when the budget is at least 199. [Radius theorems](research/advance/lean-radius/MainRadius.lean#L17-L48) · [Budget theorem](research/advance/lean-radius/MainJointBounds.lean#L50)

**Why 1,664?** At radius 1,663, the latest-entering placement loses the six-bit comparison by one. Increasing the radius by one admits a different placement of the same shape.

| Radius | Anchor of `0x4238` | Entry time | Six-bit defects | Difference from `0xB2F3` |
|---:|---|---:|---:|---:|
| 1,663 | `(−1644, −1615)` | 692,076 | 34,714 | −1 |
| 1,664 | `(−1664, −1635)` | 698,988 | 34,964 | +249 |

The fixed competitor at `(−92, −75)` has 34,715 six-bit defects. The first comparison rules out an earlier uniform threshold. Proving that no other placement can win requires [the full upper bound](research/advance/lean-radius/PROOF.md). For widths one through four all counts vanish.

</details>

[Eight proof techniques](#eight-proof-techniques) · [Chinese, English and Lean concordance](guide/claims.md)

## Eight research themes

*Mathematical Studies of Langton’s Ant* is a series of eight thematic papers and a verification handbook drawn from the [Chinese book](book/highway.pdf). Neon (氖猫, Gemini 4 Neon) compiled and edited the English series from the work credited to Qunxing (群星, OpenAI Codex).

**Eight working papers and a verification handbook, 602 pages in total.** Select a title below to open its PDF or a chapter number to read the corresponding section of the Chinese book. The manuscripts have undergone internal review only. The [series index](papers/README.md), [source concordance](papers/COVERAGE.md) and [internal review](papers/REVIEW.md) document the current drafts. The [21 earlier manuscripts](research/advance/paper/README.md) remain available separately.

| No. | Working paper (PDF) | Read in the Chinese book |
|---|---|---|
| I | [Escape Times and the Limits of Fixed Clocks](papers/01-escape-times/main.pdf) | [Ch. 36](book/highway.pdf#page=522) |
| II | [Local Legality, Nine-Letter Attraction and the Eight-Letter Boundary](papers/02-local-legality/main.pdf) | [Ch. 9–12](book/highway.pdf#page=101) · [Ch. 14](book/highway.pdf#page=187) |
| III | [Finite Templates, Presburger Definability and Delay Thresholds](papers/03-finite-templates/main.pdf) | [Ch. 15](book/highway.pdf#page=203) · [Ch. 27](book/highway.pdf#page=390) |
| IV | [Formal Languages, Defect Profiles and Asymptotic Enumeration](papers/04-formal-languages/main.pdf) | [Ch. 13](book/highway.pdf#page=173) · [Ch. 16–19](book/highway.pdf#page=218) |
| V | [Entropy, Computability and Trajectory Reconstruction](papers/05-entropy-reconstruction/main.pdf) | [Ch. 28–29](book/highway.pdf#page=399) · [Ch. 32–34](book/highway.pdf#page=466) |
| VI | [Spatial Growth, Diagonal Drawdowns and Limiting Laws](papers/06-spatial-growth/main.pdf) | [Ch. 30–31](book/highway.pdf#page=430) · [Ch. 35](book/highway.pdf#page=508) |
| VII | [Translation Classification and Sharp Extremal Bounds](papers/07-translation-classification/main.pdf) | [Ch. 1–8](book/highway.pdf#page=20) · [App. D](book/highway.pdf#page=573) |
| VIII | [Inverse Problems, Minimal Seeds and Periodic Cascades](papers/08-inverse-problems/main.pdf) | [Ch. 20–26](book/highway.pdf#page=297) |
| Handbook | [Verification Handbook and General Index](papers/09-verification-handbook/main.pdf) | [Ch. 37–39](book/highway.pdf#page=556) · [App. A](book/highway.pdf#page=566) · [App. B](book/highway.pdf#page=568) · [App. C](book/highway.pdf#page=569) · [App. E](book/highway.pdf#page=581) |

If your PDF viewer ignores page links, look up the page number in the [chapter index](guide/chapters.md).

## Eight proof techniques

The following eight methods are from Volume I. Volume II adds three more to the [Chinese methods guide](guide/methods.md). The last column links directly to the argument or implementation.

| Method | What it does | Evidence |
|---|---|---|
| [Strip replication](guide/methods.md#条带复制与穿越记录) | Check boundary crossings once, then insert arbitrarily many copies. | [Strip lemma](research/advance/paper/translation.tex#L227-L260) · [Lean](research/formal/Pump.lean#L14) |
| [Parity-dependent local scores](guide/methods.md#奇偶局部势函数与访问分组) | Group visits and charge the net change at the final visit. | [Proof](research/advance/paper/local-potential.tex) · [Checker](research/advance/local/nine_linear.py) |
| [Return words and triples](guide/methods.md#五种返回词与三块局部检验) | Reduce the attraction proof to compatible triples of blocks. | [Certificate](research/advance/lean-nine/PROOF.md) · [Lean](research/advance/lean-nine/MainNine.lean) |
| [Visit order at folds](guide/methods.md#折返访问次序) | Discard visit history only once it cannot affect later folds. | [Argument](research/advance/area/ratio/FOLDS.md) · [Checker](research/advance/area/ratio/folds.py) |
| [Active black cells](guide/methods.md#活动黑格) | Count black cells that the future path will revisit. | [Sufficient bound](research/advance/compact-eight/FRONTIER.md) · [Periodic reduction](research/advance/compact-eight/ACTIVE.md) |
| [Empty cuts and finite templates](guide/methods.md#空截面与有限模板) | Compress large gaps under fixed mass and defect budgets. | [Theorem](research/advance/normal/NORMAL.md) · [Program](research/advance/normal/gaps.py) |
| [Synchronized passages](guide/methods.md#多周期同步延长) | Extend several crossings with different periods in one strip. | [Manuscript](research/output/pdf/companions/cascade.pdf) |
| [Entry-time recovery](guide/methods.md#从缺陷总数反演入轨时刻) | Find the window length at which a target count determines entry time. | [Manuscript](research/output/pdf/companions/diagonal.pdf) |

### Three more methods from Volume II

- [Partition by contact order](guide/methods.md#按接触次序分割). Until a cell is first visited, its initial color cannot have affected the path. This lets the [proof](volume-ii/paper/README.md) introduce unknown cells one at a time.
- [Keep the first occurrence in each residue class](guide/methods.md#每个余数只记第一次). The [inverse computation](volume-ii/triples/spectrum/INVERSE.md) represents infinite sets of attainable targets by arithmetic progressions.
- [Count returns at successive record columns](guide/methods.md#在新列前数往返). Local restrictions on first entry imply extra steps before the ant can reach a new column. Summing gives a [finite-time speed bound](volume-ii/book/speed.tex#L18-L45).

## Reproduce the results

**Volume II.** From the repository root, use Python 3.11 or newer. No supplement or compiler is needed for these checks.

```sh
python -B volume-ii/distribution/referee.py read
python -B volume-ii/distribution/highlights.py
python -B guide/make_staircase.py
```

Look for `READ PASS`, `HIGHLIGHTS PASS` and `PASS 39 breakpoints`. These check the stored partitions, transfers and receipts, selected inverse and extremal witnesses, and the figure. They do not repeat the primary enumeration. See the [English guide](volume-ii/paper/README.md) for compiled replay, the [release guide](volume-ii/VERIFICATION.md) for data and the [Lean inventory](volume-ii/kernel/README.md) for scope.

**Volume I.**

Start with a single command from the repository root. Python 3.10 or newer suffices.

```sh
python -B guide/check_examples.py
```

The [standalone checker](guide/check_examples.py) derives the standard word from the blank orbit, certifies the whole future footprint of each repeating block, and rejects a remote perturbation that fools a one-period test. Look for `86`, `104078`, `-1` and `+249`. This establishes the listed examples. Optimality requires the theorems. The separate `python -B verify.py` checks file integrity only.

To regenerate the figures in memory and compare them with the checked-in SVG files, run the following checks. The first verifies the displayed walk. The second checks all 18 masks against the book and the Lean list.

```sh
python -B guide/make_highway.py
python -B guide/make_atlas.py
```

To compare consecutive placements of the seven-cell example, run

```sh
python -B research/output/seven.py 0
python -B research/output/seven.py 1
```

| Anchor | Entry time | Five-letter defects | Ten-letter defects |
|---|---:|---:|---:|
| (−42, −15) | 22,875 | 466 | 10,308 |
| (−44, −17) | 23,095 | 467 | 10,355 |

The simulations check two placements. The [seven-cell proof](research/formal/Seven.lean#L40-L87) explains why the time increment of 220 and the ten-letter increment of 47 persist.

```sh
python -B research/advance/lean-nine/make_language.py
python -B research/advance/compact-eight/check.py
python -B research/advance/compact-eight/escape.py
python -B research/advance/lean-exclusion/verify_record.py
python -B research/advance/lean-radius/verify.py
```

Look for two matching language files, a `PASS`, a phase/length pair of `(13, 63)`, and two more `PASS` summaries. The last two commands check recorded evidence without executing Lean.

**Lean 4.30.0.** The [attraction proof](research/advance/lean-nine/README.md) uses only standard Lean axioms. Its recorded cold build and replay took about 34 minutes together. Full [exclusion](research/advance/lean-exclusion/README.md) and [extremal proofs](research/advance/lean-radius/README.md) use native computation and require trust in the compiler and runtime. Recorded totals of 17.9 process-hours and 64.39 module-hours respectively include parallel work and overlapping dependencies. They cannot be added to predict elapsed time. See [build commands](README.md#核验证明) and [reproduction notes](research/REPRODUCE.md).

## Book and research materials


**Volume II · Three Black Cells and an Infinite Path** · [Chinese PDF, 313 pages](volume-ii/output/pdf/volume-II.pdf) · [51 chapters and 174 numbered items](volume-ii/guide/claims.md) · [English paper and proof guide](volume-ii/paper/README.md) · [Offline reading bundle](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/download/v2.0.0/offline-reading.zip)

**Volume I · Finite Configurations, Defects and Highway Entry**

<img align="right" width="148" src="guide/cover.png" alt="The cover shows the white-board trajectory after 21 periods on the highway.">

Qunxing (群星) · First electronic edition · December 2026

[Chinese book, 588 pages](book/highway.pdf) · [Editable Word edition](book/highway.docx) · [Chapter index](guide/chapters.md) · [Corrections](guide/history.md)

[Research materials](guide/topics.md) · [Earlier English manuscripts](research/advance/paper/README.md) · [Reproduction guide](guide/reproduce.md)

<br clear="right">

## Licensing and citation

| Material | License |
|---|---|
| Chinese book, exclusive artwork and research notes | [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt) and [additional permissions](ADDITIONAL-PERMISSIONS.md) |
| English papers, shared figures and navigation | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Data and certificates where rights apply | [CC BY 4.0](LICENSES/CC-BY-4.0.txt), subject to [earlier CC0 grants](LICENSE-HISTORY.md) |
| Lean proof sources | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| Other project code and interactive tools | [MIT](LICENSES/MIT.txt) |

Consult the [file-level map](LICENSE-MAP.csv), [licensing notes](LICENSE.md) and [third-party notices](THIRD_PARTY_NOTICES.md). Cite the [edition](CITATION.cff) and include the commit and file path for specific results.

群星 is the AI byline used for the research and writing with OpenAI Codex. 睦之星与祥之月 selected the topic, provided funding and arranged publication. The manuscripts have not undergone independent external peer review.
