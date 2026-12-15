# Paper VIII · Verification and evidence

[Paper](main.pdf) · [Two worked queries](README.md#compare-a-solved-and-an-unresolved-minimum) · [Series evidence tiers](../VERIFICATION.md)

All seven parts combine ordinary mathematical arguments (T4) with finite certificate checks (T3). The Lean cross-check of four specific families does not cover global minimum-mass claims.

| Chapter | Claim to check | Primary material |
|---|---|---|
| 20 | Full-plane partition for at most two cells, entry times and word counts | [Coverage](../../research/advance/pair-audit/COVER.md) · [Word-count laws](sections/few-clock.tex) · [Three-cell endpoint correction](sections/few-wave.tex) |
| 21 | Minimum mass for exact counts at widths five through ten | [Tables and algorithms](../../research/advance/prices/README.md) · [Four-family comparison](../../research/advance/prices/cross/CROSS.md) · [Lean source](../../research/advance/prices/cross/FourFamilies.lean) |
| 22 | Passage composition, forced suppliers and recovery of counts | [Passage analysis](../../research/advance/prices/triples/PASSAGES.md) · [Bases](../../research/advance/prices/triples/waves.py) · [Forest](../../research/advance/prices/triples/forest.py) · [Inversion](../../research/advance/prices/triples/decode.py) |
| 23 | Entry-time threshold and separate threshold for equal minimum mass | [Argument](../../research/advance/prices/tiny/DIAGONAL.md) · [Checker](../../research/advance/prices/tiny/diagonal.py) |
| 24 | Four-cell bound, remaining three-versus-four ambiguity and exact inversions | [Bounds](../../research/advance/prescribe/README.md) · [Query program](../../research/advance/prescribe/total.py) |
| 25 | Shortest lists for testing all-width attainability | [Independent tests](../../research/advance/prescribe/tests-cross/README.md) |
| 26 | Non-monotonicity and eventual quasiperiod 6,240 | [Counting proof](../../research/advance/prescribe/pairs/SCALE.md) · [Audit revisions](../../research/review/AUDIT.md) |

## Focused checks

From the repository root, run the following with Python 3.10 or later.

```sh
python -B research/advance/prices/triples/decode.py
python -B research/advance/prices/triples/forest.py
python -B research/advance/prices/tiny/diagonal.py --local
```

- The decoder checks the modular determinants 847765498, 210626002 and 575240084, the ambiguity at 4,709 standard passages, and recovery on 31 rows.
- The forest checker reports 158 orders and maximum radius 78.
- The local entry-time check reports a transition at width 59. Omit `--local` for the additional sparse and envelope checks described in the source.

For exact targets the default query returns a minimum only when the lower and upper bounds agree. The `--certificate` mode supplies geometric witnesses. The `--uniform` option reports separate all-width bounds, and `--replay` checks the returned placement.
