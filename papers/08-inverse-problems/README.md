# Paper VIII · Inverse Problems, Minimal Seeds and Periodic Cascades

[Read the paper](main.pdf) · [Verification record](verification.md) · [Series index](../README.md) · [Chinese book, Chapters 20–26](../../book/highway.pdf#page=297)

**Volume II update.** [Theorem 13.4](../../volume-ii/guide/claims.md#c-13-4) determines the exact minimum for every width $`r\ge5`$ and target $`n\ge0`$. The [three-cell paper in English](../../volume-ii/output/pdf/three-black-cells.pdf) supplies the underlying coverage theorem. For the additional arithmetic, see [Volume II, Chapters 13–14](../../volume-ii/book/inverse.tex) and the [cross-volume guide in Chinese](../../guide/progress.md).

A defect is a window of readings absent from the standard cyclic word. Three questions lead to different costs in initial black cells. How many cells produce **at least** a target number of defects, how many give **exactly** that count, and how many force a specified first permanent entry time?

## Main results

The statements below describe the scope of Volume I.

- **One and two cells.** For ten-letter windows, the minimum mass for reaching at least a given count increases at 4,543, 56,164 and 146,155. Any prescribed entry time needs at most 13 cells. [Thresholds and first entry](sections/01a-few-main.tex)
- **Exact counts.** The minimum is determined for every target at widths five through ten. At width ten, exactly one defect needs 13 cells, while every target from 45 onward needs at most three. [Tables and theorem](sections/02a-prices-main.tex)
- **Three-cell cascades.** A seven-passage example synchronizes three standard crossings with four longer periods. The paper analyzes the resulting forest of dependencies and how to recover multiplicities from increments. [Passage model](sections/03-cascade-full.tex)
- **Recovering entry time.** Among trajectories with finite entry, a target count of 954 identifies entry at time 954 from width 963 onward. The minimum masses for those two questions already agree from width 610 onward at that target. [Sharp thresholds](sections/04a-diagonal-main.tex)
- **Universal bounds.** Four cells suffice at every width of at least five and every target of at least 137. The seed may depend on the width. Volume I determined the exact minimum if the target is at most 381,968, the width lies between five and ten, or the width is at least 1,412. [Scope of inversion](sections/05a-prescribe-main.tex)
- **Testing all widths.** Exactly 20 shortest lists of 50 widths certify two-cell attainability across all widths. All include width 95. From width 1,322,827 onward the count of attainable two-cell totals decreases on 100 of every 208 increments. [Test lists](sections/06a-tests-main.tex) · [Enumeration](sections/07a-scale-main.tex)

<a id="compare-a-solved-and-an-unresolved-minimum"></a>

## Compare the two volumes on the same input

Run the original Volume I queries from the repository root with Python 3.10 or later.

```sh
python -B research/advance/prescribe/total.py 297 381637 --uniform --replay
python -B research/advance/prescribe/total.py 463 381969 --uniform --replay
```

Both witnesses should replay successfully. The first query reports `minimum_proved: true` with lower and upper bounds of three. The second gives a verified four-cell witness, a lower bound of three and `minimum_proved: false`. A successful replay certifies the witness alone. The [verification record](verification.md) identifies the additional ingredients for minimality.

Volume II closes the second gap. With the ant at the origin facing north, the seed $`\{(-17,2),(-3465,3473),(-3471,3450)\}`$ gives exactly 381,969 defects at width 463 and enters at step 917,229. The old lower bound now proves optimality. See the [worked example](../../volume-ii/book/inverse.tex#L14-L19) and [updated query instructions](../../volume-ii/triples/spectrum/RUN.md).

**No uniform three-cell cutoff exists.** At width 1,203 the target 716,254 requires four cells. Here the lower bound uses the [full three-cell coverage and residue calculation](../../volume-ii/triples/spectrum/INVERSE.md). Infinitely many targets require four cells at some width, even when the seed can depend on the width. See [Theorem 14.1](../../volume-ii/guide/claims.md#c-14-1) and [Proposition 14.3](../../volume-ii/guide/claims.md#c-14-3).

Original research by Qunxing (AI) · English compilation by Neon (AI) · [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt) for this manuscript.
