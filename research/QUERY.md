# Evaluating a single placement

[tools/placement.py](tools/placement.py) is a self-contained query tool for the domains in the paper. Its only local dependencies are [witness.py](tools/witness.py) and [wordruns.py](tools/wordruns.py). It reads no census tables or external files. Python 3.10 or later with the standard library suffices.

```sh
python tools/placement.py 1176 -42 -15 --length 5 10 25
python tools/placement.py 4238 -1664 -1635 --length 6 20 104 85501 85502
python tools/placement.py 001F 0 0 --width 1 --length 50
python tools/test_placement.py
```

The first argument is a hexadecimal mask. The remaining two arguments are its anchor coordinates. Bit $x+wy$ corresponds to the offset $(x,y)$ when `--width` is $w$ (default four). The support must touch the leftmost column and bottom row. The 16-bit input suffices for all covered shapes when the indicated width is used. Zero selects the blank grid. `--length` accepts any list of positive integers. The program always includes $N_5$ and $N_{10}$.

The output `E` is the first permanent onset, `drift` the displacement per 104 moves, and `N25`, for instance, the number of missing 25-letter windows. `active` records whether any initially black cell is read. For the seven-cell example in the first command, $E=22875$, $N_5=466$ and $N_{10}=10308$. For the second example $E=698988$, $N_6=34964$, $N_{104}=359868$, $N_{85501}=698987$ and $N_{85502}=698988$.

## Reduction to a bounded replay

First check the blank orbit by the translated-field test and calculate its read set as a finite prefix followed by forward rays. An inactive support preserves the blank word. For an active distant translation, reduce the anchor along $(-2,-2)$ to the first member of its residue class in the remote region. The exceptional ray of `0x4238` uses stride ten. Other rays use stride one.

Replay that placement on a sparse, unbounded coordinate set. Accept a periodic suffix only after a successful comparison of the translated fields on every future ray. Scan back to the last disagreement to find the exact onset. If necessary, go to the next representative until a cut certificate succeeds or the requested anchor is reached. A guard failure raises an exception. For a spliced answer `verified_anchor` is the representative, `cuts` are its two cut levels, `crossings` their common crossing count, `inserted` the number of additional strips and `step_gain` the increase in onset per strip.

The short counts use the matched histories directly through length ten. From eleven through nineteen the excursion formula applies once the two boundary regions fit. At most ten additional copies are needed for these calculations. Each branch has a fixed amount of work independent of the requested translation. Large integers still carry their ordinary arithmetic cost.

## Longer windows without expanding the whole walk

The following two operations avoid a simulation proportional to either the translation or the requested length.

**Skipping repeated excursions.** In the array of copies a strip exit either follows the unmodified root log at an exterior, or jumps one copy over to the arrival of the same ordinal. The latter jumps define the excursion permutation. Between exterior visits the pair $(t,i)$ records a time in the root log and the current copy. When $t$ recurs at a different $i$, the internal segment between occurrences is a whole cycle. Its net change is $\epsilon=\pm1$, checked at run time. Let $l,u$ be the smallest and largest copy indices on the segment, including its final arrival. With copies numbered $0,\ldots,n$, the same cycle can be traversed $n-u$ more times if $\epsilon=1$, or $l$ more if $\epsilon=-1$. Further iteration would run into an exterior. The program records the repeated word and multiplicity and continues at the resulting copy. An exterior visit clears the set of candidate repeats.

The number of exterior excursions is fixed by the root. Within each intervening path the finite internal permutation is followed until the first repeat or exit. After a skip the next traversal reaches an exterior within one turn. Thus the number and uncompressed sizes of the different pieces are bounded in terms of the base certificate. The resulting word has the same length as the root log plus $n$ times the number of strip departures. The code checks this equality.

**Matching by phases.** A 20-letter block of $W^\infty$ identifies its starting phase uniquely. Assign to each start before $E$ that phase or a missing token. Only the first $E+19$ reads are needed. For $r\ge20$, a match of length $r$ is equivalent to an uninterrupted progression of $r-19$ such phases, each advancing by one modulo 104. A progression starting before $E$ cannot continue through the token at $E$, since that would force agreement at the mismatch $E-1$. Hence if $h_m$ counts maximal progressions of $m$ tokens before $E$,

$$
 N_r=E-\sum_{m\ge1} h_m\max(0,m-r+20).
$$

For each word piece keep its token count, first and last tokens, lengths of its initial and terminal progressions, and their full length histogram. At a join, the two histograms add except possibly for one merge of the final and initial progressions. A transition between the boundary tokens decides that merge. This is associative because it gives the exact summary of concatenation. Powers use repeated squaring. To account for tokens that straddle block boundaries, process pieces from right to left with 19 letters of right context. Repeated cycles have length at least 104. All copies except the last use the first 19 letters of the next identical copy.

This gives a single finite length histogram for every requested $r\ge20$, even if the query contains both an enormous displacement and a comparable window length. The regression suite compares it with direct factor lookup on finite cases and with the independent exact expression on the long ray at scales beyond $10^{68}$.
