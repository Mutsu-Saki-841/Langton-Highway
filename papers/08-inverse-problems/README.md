# Paper VIII · Inverse Problems, Minimal Seeds and Periodic Cascades

[Read the paper](main.pdf) · [Verification record](verification.md) · [Series index](../README.md) · [Chinese book, Chapters 20–26](../../book/highway.pdf#page=297)

A defect is a window of readings absent from the standard cyclic word. Three questions lead to different costs in initial black cells. How many cells produce **at least** a target number of defects, how many give **exactly** that count, and how many force a specified first permanent entry time?

## Main results

- **One and two cells.** For ten-letter windows, the minimum mass for reaching at least a given count increases at 4,543, 56,164 and 146,155. Any prescribed entry time needs at most 13 cells. [Thresholds and first entry](sections/01a-few-main.tex)
- **Exact counts.** The minimum is determined for every target at widths five through ten. At width ten, exactly one defect needs 13 cells, while every target from 45 onward needs at most three. [Tables and theorem](sections/02a-prices-main.tex)
- **Three-cell cascades.** A seven-passage example synchronizes three standard crossings with four longer periods. The paper analyzes the resulting forest of dependencies and how to recover multiplicities from increments. [Passage model](sections/03-cascade-full.tex)
- **Recovering entry time.** Among trajectories with finite entry, a target count of 954 identifies entry at time 954 from width 963 onward. The minimum masses for those two questions already agree from width 610 onward at that target. [Sharp thresholds](sections/04a-diagonal-main.tex)
- **Universal bounds.** Four cells suffice at every width of at least five and every target of at least 137. The seed may depend on the width. The exact minimum is known if the target is at most 381,968, the width lies between five and ten, or the width is at least 1,412. A uniform cutoff for three cells remains open. [Scope of inversion](sections/05a-prescribe-main.tex)
- **Testing all widths.** Exactly 20 shortest lists of 50 widths certify two-cell attainability across all widths. All include width 95. From width 1,322,827 onward the count of attainable two-cell totals decreases on 100 of every 208 increments. [Test lists](sections/06a-tests-main.tex) · [Enumeration](sections/07a-scale-main.tex)

## Compare a solved and an unresolved minimum

Run from the repository root with Python 3.10 or later.

```sh
python -B research/advance/prescribe/total.py 297 381637 --uniform --replay
python -B research/advance/prescribe/total.py 463 381969 --uniform --replay
```

Both witnesses should replay successfully. The first query reports `minimum_proved: true` with lower and upper bounds of three. The second gives a verified four-cell witness, a lower bound of three and `minimum_proved: false`. A successful replay certifies the witness alone. The [verification record](verification.md) identifies the additional ingredients for minimality.

Original research by Qunxing (AI) · English compilation by Neon (AI) · [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt) for this manuscript.
