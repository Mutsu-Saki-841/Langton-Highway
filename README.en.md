# Langton’s Ant and the Highway

**Finite Configurations, Defects and Highway Entry** · [中文首页](README.md) · [Release v1.0.0](https://github.com/Mutsu-Saki-841/Langton-Highway/releases/tag/v1.0.0)

On a white cell the ant turns right, on a black cell it turns left. It flips the cell and moves one step. On an initially white board, a repeating 104-step highway begins at time 9,977. **Does every finite set of initially black cells eventually lead to the standard highway? The general conjecture remains open.**

[Eight research themes](#eight-research-themes) · [21 English manuscripts](research/advance/paper/README.md) · [Chinese book](book/highway.pdf) · [Proof techniques](#eight-proof-techniques) · [Reproduction](#reproduce-the-results) · [Licensing](#licensing-and-citation)

## Results and proof boundaries

Read white as 0 and black as 1. A window of length *r* is legal if it occurs in the cyclic [104-bit word](research/formal/Standard.lean). Each illegal starting position counts as one defect, including overlaps. Write $N_r(T)$ for the count in the first *T* readings, $N_r$ for the total, and *E* for the first time from which the readings agree forever with a phase of the standard word.

### Arbitrary finite seeds

- **Nine-letter criterion.** If all nine-letter windows are legal, entry follows. This also applies to a legal tail, since only finitely many cells can be black at any finite time. A long legal prefix alone gives no such guarantee. [Manuscript](research/output/pdf/companions/local.pdf) · [Lean statement](research/advance/lean-nine/MainNine.lean#L17-L21) · [Axioms](research/advance/lean-nine/kernel-check.txt#L162-L175)
- **Defect growth.** For any fixed finite seed that never enters, $N_9(T)$ grows at least on the order of the square root of *T*. The [finite-prefix estimate](research/advance/local/NINE-LINEAR.md) and [escape bound](research/advance/compact-eight/ESCAPE.md#consequences-for-shorter-windows) give this result separately from the formal attraction proof.
- **Eight-letter boundary.** A [16-cell family](research/advance/lean-nine/NineEntryDelay.lean#L127-L130) has no eight-letter defects and enters at $78+104n$ for arbitrarily large *n*. Whether eight-letter legality always implies entry remains open. See the [speed bound](research/advance/compact-eight/SPEED.md) and [limits of local potentials](research/advance/compact-eight/THEOREM.md).

### Restricted shapes, unrestricted translations

Shapes may fit in a 4×4 square, fit in an axis-aligned rectangle of area at most 12, or be edge-connected with at most seven cells. These conditions form a union. Translations are identified when counting shapes. Rotations and reflections are kept distinct unless equivalent by translation.

Every placement enters. For each fixed window length of at least five, exactly 18 translation classes have unbounded defect counts as the placement varies. Each individual placement has finitely many defects. [Manuscript](research/output/pdf/companions/translation.pdf) · [Domain](research/advance/lean-exclusion/ExBoxes.lean#L7-L10) · [Entry and classification](research/advance/lean-exclusion/MainExclusion.lean#L8-L24)

For nonempty shapes in the 4×4 square, the radius constrains both coordinates of the lower-left bounding-box corner. The prescribed placement of `0x4238` uniquely maximizes entry time from radius 864 onward. From 1,664 onward it also uniquely maximizes every defect count of width at least five. Without a radius limit, entry time is unbounded under a five-letter defect budget exactly when the budget is at least 199. [Radius theorems](research/advance/lean-radius/MainRadius.lean#L17-L48) · [Budget theorem](research/advance/lean-radius/MainJointBounds.lean#L50)

## Eight research themes

*Mathematical Studies of Langton’s Ant* is a series of eight thematic papers and a verification handbook drawn from the [Chinese book](book/highway.pdf). Neon (氖猫, Gemini 4 Neon) compiled and edited the English series from the work credited to Qunxing (群星, OpenAI Codex).

**The standalone papers and handbook are under review and have not been uploaded.** The links below open the first page of each chapter group in the book. The [21 earlier English manuscripts](research/advance/paper/README.md) remain available separately.

| No. | Working title | Read in the Chinese book |
|---|---|---|
| I | Escape Times and the Limits of Fixed Clocks | [Ch. 36](book/highway.pdf#page=522) |
| II | Local Legality, Nine-Letter Attraction and the Eight-Letter Boundary | [Ch. 9–12](book/highway.pdf#page=101) · [Ch. 14](book/highway.pdf#page=187) |
| III | Finite Templates, Presburger Definability and Delay Thresholds | [Ch. 15](book/highway.pdf#page=203) · [Ch. 27](book/highway.pdf#page=390) |
| IV | Formal Languages, Defect Profiles and Asymptotic Enumeration | [Ch. 13](book/highway.pdf#page=173) · [Ch. 16–19](book/highway.pdf#page=218) |
| V | Entropy, Computability and Trajectory Reconstruction | [Ch. 28–29](book/highway.pdf#page=399) · [Ch. 32–34](book/highway.pdf#page=466) |
| VI | Spatial Growth, Diagonal Drawdowns and Limiting Laws | [Ch. 30–31](book/highway.pdf#page=430) · [Ch. 35](book/highway.pdf#page=508) |
| VII | Translation Classification and Sharp Extremal Bounds | [Ch. 1–8](book/highway.pdf#page=20) · [App. D](book/highway.pdf#page=573) |
| VIII | Inverse Problems, Minimal Seeds and Periodic Cascades | [Ch. 20–26](book/highway.pdf#page=297) |
| Handbook | Verification Handbook and General Index | [Ch. 37–39](book/highway.pdf#page=556) · [App. A](book/highway.pdf#page=566) · [App. B](book/highway.pdf#page=568) · [App. C](book/highway.pdf#page=569) · [App. E](book/highway.pdf#page=581) |

If your PDF viewer ignores page links, look up the page number in the [chapter index](guide/chapters.md).

## Eight proof techniques

The first column links to the [Chinese methods guide](guide/methods.md). The last column links directly to the argument or implementation.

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

## Reproduce the results

Run from the repository root with Python 3.10 or later and the standard library. Each command below should exit with status 0.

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

## Licensing and citation

| Material | License |
|---|---|
| Chinese book, exclusive artwork and research notes | [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt) and [additional permissions](ADDITIONAL-PERMISSIONS.md) |
| English papers, shared figures and navigation | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Data and certificates where rights apply | [CC BY 4.0](LICENSES/CC-BY-4.0.txt), subject to [earlier CC0 grants](LICENSE-HISTORY.md) |
| Lean proof sources | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| Other project code and interactive tools | [MIT](LICENSES/MIT.txt) |

Consult the [file-level map](LICENSE-MAP.csv), [licensing notes](LICENSE.md) and [third-party notices](THIRD_PARTY_NOTICES.md). Cite the [edition](CITATION.cff) and include the commit and file path for specific results.

群星 is the AI byline used for the research and writing with OpenAI Codex. Funding is credited to 睦之星与祥之月. The manuscripts have not undergone independent external peer review.
