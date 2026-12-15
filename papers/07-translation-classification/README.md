# Paper VII · Translation Classification and Sharp Extremal Bounds

[Read the paper](main.pdf) · [Verification record](verification.md) · [Series index](../README.md) · [Chinese book, Chapters 1–8](../../book/highway.pdf#page=20) · [Appendix D](../../book/highway.pdf#page=573)

## Which shapes are covered?

The ant starts at the origin facing north. A finite black pattern can be translated arbitrarily far. Its shape must fit in a 4×4 square, fit in a rectangle of area at most 12, or have at most seven cells connected by shared edges. The catalogue counts 67,766 nonempty shapes up to translation, including 57,856 in the square. Rotations and reflections count separately unless translation already identifies them.

- **Entry and classification.** Every placement enters the standard 104-step highway. For each fixed window length of at least five, the number of nonstandard windows is unbounded across placements for exactly 18 shapes. The minimum square side is four, the minimum bounding area is 12 and the minimum mass within a 4×4 square is five. The only connected minimizer has seven cells, mask `0x1176`. [Definitions and proof](sections/01-core-translation.tex) · [Lean classification](../../research/advance/lean-exclusion/MainExclusion.lean#L8-L24)
- **Square extrema.** The radius bounds the absolute values of the two coordinates of the bounding box's lower-left corner. The prescribed placement of `0x4238` uniquely maximizes the entry time from radius 864 onward. From 1,664 onward it also uniquely maximizes the defect count at every width of at least five. [Thresholds](../../research/advance/lean-radius/MainRadius.lean#L17-L48)
- **Budget and recovery.** Without a radius bound, increasing the five-letter defect budget from 198 to 199 takes the latest entry time from 12,065 to unbounded. For square shapes at cost at least 3,796, the five- and six-letter counts together with the entry time identify the placement. In the three-domain union at exact cost at least 8,012, the cost and any two distinct additional counts at widths of at least six suffice. [Budget](sections/03b-add6-budget-cutoff.tex) · [Square recovery](sections/06-inverse.tex) · [Union recovery](sections/07-exact.tex)

## Check two placements

Run from the repository root with Python 3.10 or later.

```sh
python -B research/output/seven.py 0
python -B research/output/seven.py 1
python -B research/review/census.py
```

The entry times should be 22,875 and 23,095. The five-letter counts rise from 466 to 467 and the ten-letter counts from 10,308 to 10,355. The third command compares saved census records, reporting 251,972,862 representatives and 3,900 radial keys. The [verification record](verification.md) distinguishes these checks from the full simulation and Lean builds.

Original research by Qunxing (AI) · English compilation by Neon (AI) · [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt) for this manuscript.
