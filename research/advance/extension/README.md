# Beyond the square

The union contains the nonempty square class, all shapes of bounding area at most twelve, and all edge-connected shapes with at most seven black cells. This package treats their union up to translation, with a fixed north-facing ant at the origin. The anchor is the lower left corner of the tight box. Its radius is the maximum of the absolute coordinates of the anchor. The estimates below do not assert anything about arbitrary finite patches.

## Try it

Use Python 3.10 or newer without optimization. These commands run from the project root and use only the standard library. Integers are exact. Inputs and outputs use step zero for the initial pose, before the first turn.

~~~sh
python -B advance/extension/menu.py 8 --length 10 --exact --replay
python -B advance/extension/menu.py 8 --length 10 --square --replay
python -B advance/extension/menu.py 2701 --radius 8179 --length 51654
python -B advance/extension/menu.py 5731 --exact --onset
python -B advance/extension/menu.py 8255 --exact --radius 14698 --length 6 --square
python -B advance/extension/arbitrary.py 5109 6 20145 187089
python -B advance/extension/arbitrary.py 5297 937172 1125503 1125503
python -B advance/extension/arbitrary.py 8011 18 255374
python -B advance/extension/loss.py 6 11 238 239 937171 937172
~~~

The first three maxima are 610, 519 and 350483. The fourth query has unbounded onset and the fifth is infeasible. The next two queries each return two different masks. The eighth returns a complete half-ray. The last prints minimum permanent prices for recovery up to a point or one half-ray, with null for no finite threshold.

* [menu.py](menu.py) maximizes one count or onset. It returns one attaining placement or a description of an unbounded ray. Omit `--exact` for an upper budget, `--square` for the union, and `--radius` for all translations. The last feasible point on each increasing family is considered separately. On ordinary rays the least plateau index suffices at any finite length when the radius is unrestricted. The optional replay uses [the table-free interpreter](../../tools/placement.py).
* [arbitrary.py](arbitrary.py) inverts any length at least six at prices of at least 3795. Supply the price, length, count and optionally onset. The output includes all solutions, even non-maximizers. A ray denotes every anchor obtained from the reported anchor by subtracting the same nonnegative even integer from both coordinates. An empty list means no solution. With an onset each ordinary branch contributes at most one point. Without it the score is strictly increasing to a plateau, so binary search and a check of adjacent predecessors suffice.
* [invert.py](invert.py) is a short-window decoder and high-price inventory check. [loss.py](loss.py) gives the sharp thresholds when the onset is unknown. It uses a sparse arithmetic list and needs no large simulation.

### Data conventions

A combined mask code is `65536*g + mask` with groups 0 through 6 in the order `4x4, 1x12, 12x1, 2x6, 6x2, 3x5, 5x3`. Group width is the row stride. The actual shape may occupy less space. Bit `x + stride*y` specifies the initial cell relative to the anchor. The CLI separates group and mask.

The exact zip files are indexed by price. H gives the price and numbers of finite, ordinary and exceptional entries. S stores (price, length, count, code, x, y). C stores (price, code, x, y, intercept, p), the p ascending moving match lengths plus one, then pairs of fixed match length and multiplicity. Inactive translations are represented for maximization by the blank reading at the minimum possible radius. The first feasible inactive square mask is 1 at (−8,−7). The non-square inactive masks cannot add a new value. Curves for arbitrary inverse queries are stored separately without dominance pruning.

## Main results and certificates

The proof is in the last sections of the [translation manuscript](../paper/tr-extension.tex) and the [Chinese chapter](../thesis-cn/extension.tex). Curve formulas follow from [the ordinary branch argument](../strips/STANDARD.md) and the [radius analysis](../strips/JOINT.md). All comparisons use integer arithmetic.

* [audit.json](data/audit.json) reconciles the extra 9,910 shapes with the census. There are 39,576,069 direct cases, 576 predecessors and 359,548 ordinary roots. Summing the certificate step count gives 651,813,584,723. The aligned replay tests positions 0 through 3 on every extra ordinary ray. The shortest moving match for each p from 1 to 5 measures 6389, 1933, 2336, 2245 and 3877 respectively.
* [prices.csv](data/prices.csv) and [costs.json](data/costs.json) tabulate changes to the early budgets. The five sharp exact and ceiling price thresholds are unchanged. [fibres.csv](data/fibres.csv) counts all fibres, including the 3,244 infinite prices. At cost 199 infinitely many inactive placements must also be included. [low.csv](data/low.csv) lists all low-price simultaneous winners. At exact prices the five-length list 6, 7, 8, 10, 1279366 is optimal.
* [difference.csv](data/surface/difference.csv) gives each positive difference between the two ceiling maxima without radius constraints as `a+d*r` on an inclusive interval of lengths starting at six or later. A blank upper endpoint means infinity. Missing pairs have difference zero. The only unbounded differences occur at budgets 225 and 226. The largest difference at any other budget is 3159. See [the reduced surface](data/surface/stats.json) and [the sharp quadrants](data/corners.json).
* [inversion.json](data/inversion.json) certifies the short inverse problem. [all_lengths.json](data/all_lengths.json) gives all twenty pairs at price at least 3795 with equal price and onset, with their exact intervals of indistinguishability. Null upper endpoints mean infinity. At 5109 the masks 0A31 and 0AB1 both at (−72,−34), stride 12, differ only on a cell never visited. No additional observable made solely from the readings can remove that obstruction.
* [failures.csv](data/failures.csv) contains additional failures without onset at prices at least 5110. The row `b,L,H,d,k` covers the lengths `L+d*i` with `i>=0` and length at most H. H=0 means infinity. Kind 1 is a stationary pair and kind 2 involves a moving branch. Always include the two symbolic exceptions 11 and `104*b−47114` at every price. The 628 rows need not be disjoint. Outside these exceptions the inverse image at fixed price is empty, a singleton, or a full half-ray. Exactly 779548 lengths work simultaneously at every price from 5110 on.
* [coverage.txt](data/coverage.txt) compares the uncompressed intermediate rows with the three actual stored menus. Each retained row comes from one input row. All other rows are dominated by a retained placement with qualifying price and radius. For each parity the alternate verifier checks every breakpoint of the moving penalties and every static knot. Exact-price dominance is only applied within one price. This test certifies the final compression. The classifications of trajectories and the comparison of all ties use separate arguments.

## Checks with supplied data

~~~sh
cd advance/extension
python -B invert.py --check
python -B arbitrary.py --check
python -B replay.py
python -B loss.py
python -B cross.py
python -B costs.py
python -B corners.py
python -B test.py
~~~

The twenty pairs have been confronted with their actual placements in 338 boundary observations. The scalar progression comparison used 3,847 independent inverse queries including 1,347 ambiguous cases. The regression suite also includes 324 comparisons to the separate unrestricted-radius sweeps, 480 exact-price prefix comparisons, 124 finite replays, four unbounded rays, fourteen infeasible cases and 1,248 decoder checks. Some tests use translations larger than 10 to the power 35. The drivers also validate optional-tie and feasibility transitions.

## Regeneration from the census

Use a disposable copy for regeneration. These commands write generated data files. Do not pass `-O` to Python, since the arithmetic checks require assertions. A C++17 compiler with threads is required. The commands below use POSIX notation from the project root. The checked build on Windows used Zig C++ with the same language and optimization flags. Replace the executable names as needed. The two raw directories must be fresh, or contain a complete matching run. The programs decline to overwrite some intermediate products. Eight is the worker count and can be changed.

~~~sh
S=tmp/advance-joint
D=tmp/advance-extend
mkdir -p "$S" "$D"
python -B advance/budget/prepare.py tmp/advance-budget
c++ -O3 -std=c++17 -pthread advance/joint/joint.cpp -o "$S/joint"
"$S/joint" 8 "$S" tmp/advance-budget/branches.csv all
python -B advance/extension/prepare.py "$D"
c++ -O3 -std=c++17 -pthread -I "$D" advance/extension/extend.cpp -o "$D/extend"
"$D/extend" 8 "$D"
c++ -O3 -std=c++17 -pthread -I "$D" advance/extension/merge.cpp -o "$D/merge"
"$D/merge" "$S" "$D" square
"$D/merge" "$S" "$D" extra
python -B advance/extension/bundle.py "$D" square extra
python -B advance/extension/audit.py "$D"
python -B advance/extension/prepare_cover.py "$D"
c++ -O3 -std=c++17 -I "$D" advance/extension/cover.cpp -o "$D/cover"
python -B advance/extension/cover.py "$D/cover" "$S" "$D"
python -B advance/extension/high.py prepare "$D"
c++ -O3 -std=c++17 advance/extension/high.cpp -o "$D/high"
"$D/high" "$D/high.txt" "$D/high.csv"
python -B advance/extension/high.py bundle "$D"
python -B advance/extension/surface.py
~~~

Then run the checks above. The high replay reconstructs each of the 7,944 isolated points once and all 177 ordinary roots at indices 0 through 5, totalling 1,527,430,197 read sites. The short profiles are checked from the original bits. The geometric argument for extending the matches beyond these levels is separate. The final dominance check imports the arithmetic of [the square coverage verifier](../coverage/verify.cpp) with a larger fixed radius guard and matching even and odd test radii. The portability helper [prepare_cover.py](prepare_cover.py) emits that exact excerpt. It makes no change to the inequalities.

These files are conventional computer-assisted results. The formal scope for the original classification and the price, radius and length claims is documented separately in [lean-exclusion](../lean-exclusion/README.md) and [lean-radius](../lean-radius/README.md).
