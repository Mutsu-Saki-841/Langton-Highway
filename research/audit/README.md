# Independent full trajectory replay

[check.cpp](check.cpp) is a standalone C++17 verifier for the seven families.
It imports no project code. It rebuilds the empty-board walk, the word, the
first-contact checkpoints, all normalized masks and the finite anchor sets.
It uses the original census output to select each proposed ray base and cut
and to compare answers. The ray coverage check also detects missing, duplicate
or wrong-residue rows.

All 29 units passed. The replay covered 67,766 normalized masks and
251,972,862 placements. The total $\sum(S+104)$ was 4,056,474,277,912.
After the shared prefixes, the simulator executed 1,727,756,947,188
individual updates and the verifier compared 3,900 radial maxima with
their witnesses. The two finite maxima occurred at the same 4×4 placement,
mask 45811 and anchor $(-92,-75)$, with $E=320197$ and $D=173750$.

| Finite cases | Number | Comparison with the original run |
|---|---:|---|
| Near | 249,776,830 | Per-mask totals and extrema, radial maxima |
| Skipped ray predecessors | 3,515 | Included in the corresponding ray-unit aggregates |
| Certified ray bases | 2,192,517 | Every record and crossing certificate, plus aggregates |

The defect increment was zero on 2,192,490 branches, 47 on 17 and 1,324
on 10. The last ten cover the ten residues of a single ordinary lane.

The per-unit log is [verified.csv](verified.csv). Its columns
`S_plus_104_sum` and `replayed_steps` distinguish the published sum of
aligned certification times from the number of individual ant moves
computed after first contact. The latter excludes the shared blank prefix
and the separate traversal of the crossing words. The histograms use
`key=count` entries separated by vertical bars. [summary.json](summary.json)
collects the totals, the combined histograms and SHA-256 digests of the
source and canonical CSV. Group extrema in the JSON are arrays
`[value, mask, bx, by]` over the finite placements that were replayed.
They impose no upper bound on the infinitely extended families.
Elapsed times and worker counts in a fresh run can change the CSV digest.

## Reproduction

Run in the parent directory, `langton-three`. The full original census output
and the count tables must be present. The verifier reads
`counts/[group/]anchors.csv`, `counts/[group/]by-mask.csv`,
`tmp/full`, `tmp/direct/chunk00` through `chunk15`, and
`tmp/slim/<group>-{rays,direct}`. It checks the relevant `stats-*.csv`,
`rays-*.csv` and `radii.csv` files in these directories.

For a fresh checkout with no `tmp/` directory, the project's census driver
can create this layout. Run
`python tools/reproduce.py --full --exe PATH_TO_CENSUS --raw tmp` before
creating `tmp/audit`. If a completed raw census is already available under
another name, point `tmp` at that directory in a separate working copy.
The compact published tables alone omit some of the raw witness fields.

```sh
mkdir -p tmp/audit
c++ -std=c++17 -O3 -pthread audit/check.cpp -o tmp/audit/check
tmp/audit/check 16 all >tmp/audit/all.csv 2>tmp/audit/run.log
node audit/collate.cjs tmp/audit/all.csv >tmp/audit/verified.csv 2>tmp/audit/summary.json
```

On Windows the build used Zig 0.14.1 with
`zig c++ -O3 -std=c++17 audit/check.cpp -o tmp/audit/check.exe`.
The program lowers its own priority on Windows. The first argument selects
the number of worker threads. The remaining arguments select work units.
`rays` runs all seven ray units. `near` runs all 22 direct units. Individual
units include `r4x4`, `n00` through `n15`, `r1x12`, `n1x12`, and the
analogous names for the other rectangular groups. The last command accepts
multiple CSVs from disjoint runs. It uses only Node built-ins, requires
all 29 units exactly once, and compares aggregate counts, step sums,
delay and full-strip histograms and extreme witnesses against every
`summary.txt`. Its JSON output goes to standard error.

For a short test of the comparison layer, run
`node audit/probes.cjs >tmp/audit/probes.csv`. It first accepts the
unaltered 3×5 ray and direct units. It then changes one field or row at
a time in private copies under `tmp/audit` and demands rejection at the
specified check. The [probe log](probes.csv) records both positive controls
and 21 deliberately corrupted inputs. A pass for a corrupted input means
the verifier rejected it for the expected reason.

An optional last step checks the exported data tables against these raw
files and the new group summaries. Run
`node audit/published.cjs tmp/audit/summary.json >tmp/audit/published.json`.
This compares every field of every branch after sorting the records, the
dynamic columns of each shape from `direct` onward, all 4×4 radius maxima,
and the size, step and extremum fields for the seven groups in
`data/results.json`. The [export check](published.json) uses Node's built-in
gzip reader and keeps both branch lists in memory during the comparison.
For equal maxima, each original unit and the merged radius table prefer
the lexicographically least witness. When the published shape table
combines the winners of the near and ray units, it uses the larger of
their two witness tuples on a tie. The export check follows this convention.

## Dynamics and stopping criterion

Start at the origin facing north. White is 0, turns right, and becomes black.
Black is 1, turns left, and becomes white. A move follows the turn. Time
indexes the source cell of the move, starting at zero.

* A reference walk on an ordered set of coordinate pairs generates the
  empty-board reads. The 104 reads starting at 9977 give the primitive word
  $W$. The verifier constructs its 84 distinct cyclic length-ten windows.
* Until the first visit to a seed cell, the perturbed path and every read
  agree with the empty-board path. Just before that visit the memory is the
  disjoint union of the empty-board memory and the seed. A checkpoint for
  each first visit stores this memory without the seed, the heading and
  the rolling read history and defect total. The seed is inserted for each
  individual placement. This skips only a mathematically identical prefix.
* The dynamic replay alternates horizontal and vertical moves. The sign of
  the next displacement is updated by XOR with the read bit, with one extra
  XOR on vertical moves. A generation-tagged square of side 2176 holds the
  cells. A margin check before each group of at most 16 moves guarantees
  that there is no clipping, wraparound or off-board write. The verifier
  fails on exhaustion of its working square or step budget.

The infinite tail check is based on a precomputed necessary memory pattern.
For each heading, force one block of $W$ from relative position zero.
Let $F$ be its source sites, $P$ the sites used an odd number of times
and $\delta$ the displacement. The heading is restored, and both
coordinates of $\delta$ have absolute value two. The complete future read
set is the union $U=\bigcup_{n\ge0}(F+n\delta)$ of 22 arithmetic rays.
On those rays construct the finite black pattern

$$
A(u)=\bigoplus_{j\ge1}1_P(u+j\delta).
$$

The verifier directly executes a block on this pattern, checks every read
against $W$, and checks $(A\mathbin{\triangle}P)(u+\delta)=A(u)$
on each ray. All nonzero terms are confined to the first 104 ray indices,
since two sites in a 104-step block have coordinate differences at most
103. Closure then gives $W^\infty$ by induction. Conversely a different
initial colour anywhere on $U$ changes a read at the first encounter of
such a discrepancy. The comparison with the live board scans each ray to
the edge of the visited vertical range or square, then checks that no
required black bit remains. Beyond this bound all cells are white.

After a matching block ending at time $T$, the verifier accepts only if
the memory at $T$ matches the pattern on all future rays. It extends the
word backwards by testing equality at distance 104 until the first
mismatch. This yields the least periodic start $E$ and the first aligned
start $S=E+((T-E)\bmod104)$. Primitivity makes the alignment unique.
Even if an earlier matching block overlaps a skipped prefix, an eventual
periodic tail supplies another complete block, and backward comparison uses
the saved empty-board reads when necessary. Every illegal length-ten
window is counted once at its ending step. No further defect is possible
once a complete aligned block has been read and accepted.

## Coverage and comparison levels

Write $h(x,y)=-x-y$. An anchor $b$ is near for mask $m$ if at least
one selected offset puts a cell below height 256 and at least one selected
offset lies on the empty-board path after translation by $b$. The two
offsets may differ. The code rebuilds the candidate anchor data from the
empty-board path and compares every bit with the count tables. The maximum
empty-path height before 9977 is 21. The first aligned block spans heights
5 through 15 and the tail gains four height units per block. All offsets
have coordinate sum at most 11. A near anchor therefore has height below
267 and all its cells do too. From time $9977+66\cdot104=16841$ onward
the blank path stays at height at least 269. The 45,000-step checkpoint
table more than covers the finite contact list.

Beyond the cutoff each ordinary lane is represented by
$(b_x-b_y,b_x\bmod2)$, derived by subtracting every shape offset from
one period of the empty path. The level is
$q=\lfloor(\min_z h(b+z)-256)/4\rfloor$, with $z$ running over the
occupied offsets. Each lane must occur exactly once, except for the
$4\times4$ mask `0x4238` on lane $(-29,0)$, where all ten residue
classes modulo 10 are required. Each skipped predecessor in the same
residue, at levels $q-k,q-2k,\ldots\ge0$, is explicitly replayed.

For every ray the verifier compares $E,S,D,\delta$ with the record,
checks separation by the two cuts, and reconstructs both ordered crossing
words from time zero. Each event contains its arrival coordinates, heading,
the last up to nine reads with a length sentinel, and its preperiod marker
or post-onset phase relative to $S$. The high-cut coordinates are mapped
back by $(2k,2k)$ before exact vector equality is tested. The source of
the final mismatch is required to be outside the strip. One whole aligned
block and any further blocks needed to clear the strip are traversed.
The block's height range and signed drift then exclude every future
crossing. Four further quantities are compared per row.

* The number of strip departures strictly before $E$ gives the delay.
* The number of illegal windows ending at a strip source gives the defect increment.
* The two words have the reported common crossing count.
* All strip departures, including later periodic ones, give the reported total.

Every near and extra placement is dynamically replayed. The original
direct files retain aggregate data, so the comparison for those cases is
by mask. It covers counts, $\sum(S+104)$, maximum $E$ and maximum
$D$ with coordinates and deterministic tie breaks. The same checks
cover each ray unit along with its per-mask delay histogram. All units also
compare every maximum $E$ and witness grouped by
$(k,\mathrm{delay},\max(|b_x|,|b_y|))$, with zeros for the first two
entries on direct and extra placements.

This is a second native computation of the finite evidence. The induction
that extends a passing crossing certificate to infinitely many translates
is a separate mathematical argument.
