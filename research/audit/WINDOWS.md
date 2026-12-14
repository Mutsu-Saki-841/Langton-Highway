# Independent short-window census for 4×4

[window-check.cpp](window-check.cpp) reuses the frozen ant dynamics, domain
and input readers in [check.cpp](check.cpp). Its new observer computes
the six counts $N_5,\ldots,N_{10}$ with a difference array. Neither C++
file includes the primary enumerator. See the [trajectory audit](README.md)
for the proof of first-contact skipping and the infinite-tail test.

## Finite maxima

The finite list has 210,200,761 near placements, 2,939 skipped ray
predecessors and 1,832,969 certified bases, for a total of 212,036,669
replays. The [unit records](window-units.csv) separate the 16 near chunks
and the combined ray unit. The [maximum table](window-maxima.csv) records
decimal masks. The hex values below use bit position $x+4y$.

| Length | Maximum | Mask | Anchor |
|---:|---:|---|---|
| 5 | 8,630 | `0x0CA3` | $(20,-5)$ |
| 6 | 34,715 | `0xB2F3` | $(-92,-75)$ |
| 7 | 67,408 | `0xB2F3` | $(-92,-75)$ |
| 8 | 109,416 | `0xB2F3` | $(-92,-75)$ |
| 9 | 145,469 | `0xB2F3` | $(-92,-75)$ |
| 10 | 173,750 | `0xB2F3` | $(-92,-75)$ |

The [growth table](window-growth.csv) lists the 27 positive-increment
branches with the six values at the base and the six gains per insertion.
In particular at radius 1663, the unique onset winner has
$N_6=16214+74\cdot250=34714$. The finite length-six witness beats it by
exactly one. At radius 1664 the same branch advances to its next copy and
attains $N_6=34964$. The [margin table](window-margins.csv) reports each
candidate value and its signed gap to the largest rival in the comparison
below. It covers the last failing radius and the first twenty successes.

## Reproduction

Run in `langton-three` with the raw 4×4 census in `tmp/full` and
`tmp/direct/chunk00` through `chunk15`. The window-enabled release census
supplies the `factors-*.csv` files under `tmp/release/full` and
`tmp/release/direct/chunk00` through `chunk15`. On a fresh checkout with
no `tmp` directory, restore the input tables and run both independent
observers from the project root. These commands use Python 3.10 or later,
Node 18 or later and a C++17 compiler.

```sh
python tools/units.py --restore tmp
node audit/window-report.cjs --stage
c++ -std=c++17 -O3 -pthread audit/window-check.cpp -o tmp/audit/window-check
c++ -std=c++17 -O3 -pthread audit/window-high.cpp -o tmp/audit/window-high
tmp/audit/window-high 16 >tmp/audit/window-high.csv
tmp/audit/window-check 16 all >tmp/audit/window-units.csv
node audit/window-report.cjs tmp/audit/window-units.csv
```

To rerun the primary census from scratch, replace the first command by
`python tools/reproduce.py --full --exe PATH_TO_CENSUS --raw tmp` using
the compiled window-enabled primary executable. Both workflows leave the
same input layout for the independent runs.

The staging command checks all 17 raw units and copies only their
`factors-*.csv` files into `tmp/release`. It creates `tmp/audit` for the
replay and refuses to overwrite an existing `tmp/release`. If using the
original two runs, skip the first two commands and make sure
`tmp/audit` exists. The reporting command accepts one or more disjoint
unit logs. It requires the full set, rechecks their totals against the
frozen audit, compares all merged triples with `data/windows.csv.gz` and
the six group maxima with `data/maxima.csv`, and rebuilds the compact
reports under `tmp/audit/window-report` using Node built-ins.

Windows runs used Zig 0.14.1 and `zig c++ -O3 -std=c++17`. The first
argument is the worker count. The remaining arguments can instead select
`r4x4` for the ray unit including skipped predecessors, or `n00` through
`n15` for individual near units. The program writes the per-mask winners
to `tmp/audit/window-<unit>.csv` and the positive-increment records to
`tmp/audit/window-growth.csv`. Standard output is a unit log, and progress
is reported on standard error. A comparison failure terminates the run.

## Counting the observations

For each length $r$ from 5 through 10, form the set of words starting
at the 104 cyclic positions of $W$. The set sizes are 27, 42, 59, 73,
79 and 84. For a stream prefix of length $n$, put $m=\min(n,10)$.
Consider the suffixes of that prefix of lengths 5 through $m$. If a suffix
is absent from the cyclic language, every longer suffix is absent too.
The illegal lengths therefore form a single interval $[j,m]$ or the
empty set.

The program tabulates $j$ for each word of length at most 10, retaining a
leading length sentinel for short prefixes. At each right endpoint it
increments the bucket for $j$. If fewer than ten bits are available it
also decrements the bucket for $m+1$ so that nonexistent longer windows
are excluded. An empty interval contributes only to an unused bucket.
After ten bits the lower ten bits index a lookup table and one bucket
increment suffices. Six prefix sums of the buckets recover all counts.
The blank prefix has its own cached bucket states. There are no packed
multi-counter words or carries between counters.

The last possible illegal window starts at $E-1$ and has length at most
10. The scan therefore stops after the read at zero-based index $E+8$.
The program checks the resulting $N_{10}$ against the older rolling
observer on every placement. For each certified ray it also counts the
same endpoints restricted to departures in the strip, including those
after $E$, and checks the length-ten increment. The previously verified
crossing events preserve the last up to nine reads, including their length,
so one strip insertion adds exactly these six totals.

## Comparisons

In each unit the new program checks the number of cases, the aligned
step sum and the maximum $N_{10}$ with its witness against the trajectory
audit inputs for every mask. It then compares all six maxima and both
coordinates of every witness with the new factor files. Each unit uses
the lexicographically least witness for ties. The published per-mask
merge takes the lexicographically greater triple $(N_r,b_x,b_y)$ of
the near and ray winners. Across masks, a tied value takes the least
mask. The logs retain the unit-level comparison before this merge.

For each ordinary lane the ray base and the explicitly replayed skipped
predecessors are disjoint from the near placements. A base at level $q$
with width parameter $k$ contributes predecessors at
$q-k,q-2k,\ldots\ge0$. The wide exceptional lane is split into all ten
residues. Thus a count on the ray unit includes the finite predecessors
exactly once.

## Independent high-onset screen

[window-high.cpp](window-high.cpp) checks the additional finite screening
calculation for lengths 5 through 21 in [SHARP.md](../SHARP.md).
It builds a deterministic automaton with 1,487 states, one per distinct
cyclic factor of length at most 21 including the empty word. After reading
one bit, keep the longest suffix of the old state followed by that bit
which is in this language. The transition is exact because every prefix
of a legal word is itself legal. The suffix of a legal word is legal too,
so all lengths up to the current state length are legal at that endpoint.

For a tested stream with $T=E+20$ reads, let $f_j$ count the visits to
states of length $j$ after each read. Then

$$
 N_r=T-r+1-\sum_{j=r}^{21}f_j.
$$

This calculation uses neither the short-window difference array above
nor the primary high-onset checker. It verifies $N_{10}$ against the archived
observer on every screened trajectory with $E\ge190000$.

The screen selects all 270 masks whose maximum finite onset reaches
190,000 from the original statistics. It replays their 983,652 near
placements and 136 skipped predecessors. Of these, 801 and 11 respectively
reach the threshold. Each of the 31 ordinary ray roots at or above that
threshold is also tested at the first ten translations, with an independent
check of the predicted onset. For these 310 tests and the other two
groups, the program compares all 51 rows of values and witnesses with
[data/peaks.csv](../data/peaks.csv). The [replay log](window-high.csv)
retains the independently computed rows. The reduction to this screening
set for the longer lengths uses the separate mathematical bounds in the note.

## Finite comparison for the common maximizer

Here $R$ bounds the infinity norm of the anchor. This check covers $E$
and lengths 5 through 10. The arguments for longer windows are separate.
For a ray base $b$, write $s=\|b\|_\infty$. The base coordinates are
negative and adding one copy translates both by $-2k$. At radius $R\ge s$
the last affordable copy has index

$$
 n=\left\lfloor\frac{R-s}{2k}\right\rfloor.
$$

For each statistic the value at that copy is the base value plus $n$
times the strip increment. The increments are nonnegative, so this
last copy supplies an upper bound for that whole branch at $R$.

The test compares the target base `0x4238` at $(-164,-135)$ against the
following finite list. For the target itself, include its preceding copy
in the competitors. Earlier copies have smaller values.

* Include the finite maxima over near placements, skipped predecessors and
  bases. The inactive placements follow the empty-board walk and are below
  those bounds.
* For $E$, include every previously verified pair of step and radius at
  its maximum onset. Use the original `tmp/full/radii.csv`, grouped by
  $(k,\mathrm{delay},s)$. The ten wide branches have distinct base radii,
  so omitting the target row hides no competing onset in its class.
* For each $N_r$, include every other positive-increment branch. A zero
  length-ten strip contribution implies a zero contribution at each
  shorter length in this census, as verified at every branch by the
  separate strip pass. Their values are already bounded by finite maxima.

Every copy step in radius is 2 or 20. Increasing $R$ by 20 therefore adds
ten ordinary increments or one wide increment. The largest ordinary
onset gain is $10\cdot624=6240<6912$. At lengths 5 through 10, ten times
the ordinary positive increment vector $(1,7,16,24,36,47)$ is
coordinatewise smaller than the wide increment vector
$(63,250,521,817,1096,1324)$. Every wide branch gains that same vector.
Consequently a strict gap over every rival at all twenty radii from 1664
through 1683 persists at every larger integer radius.

As a further check, all six finite witnesses are available at radius 92.
The report enumerates the positive branches at every radius from 92 through
1663 and checks that none beats both the finite maximum and the target
branch when available. It also checks the strict onset gap separately
at every radius from 864 through 1683.
