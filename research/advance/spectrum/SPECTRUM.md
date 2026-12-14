# Prescribing the first permanent highway time

Normalize the head to the origin facing north. E is the least e≥0 such that all readings from time e onward agree with a phase of the 104-letter highway W. The first reading is numbered 0. Define λ(e) as the minimum initial black population with E=e. There is **no local legality condition**. Under the stronger hypothesis of a 9-legal future the different answer is in [entry](../entry/README.md).

For every integer e≥0 an exact entry is attainable. The largest λ is 13, attained just at e=1,2,4,5,6. For the first time 0 the answer is 11. Define C(m) as the first index from which every integer is attained with at most m cells. The results are

| m | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | ≥13 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C(m) | ∞ | ∞ | 955 | 211 | 137 | 62 | 58 | 47 | 40 | 36 | 32 | 14 | 7 | 0 |
| least single attainable time | 9977 | 310 | 162 | 126 | 67 | 62 | 49 | 45 | 40 | 24 | 17 | 0 | 0 | 0 |

The same attainment answers apply with exactly m sites, as a finite prefix and a drifting periodic tail miss infinitely many cells. Timing and minimizing the eventual entry are different tasks. For instance four sites attain 67, but not 136.

[query.py](query.py) constructs a minimum seed and counts all minimum seeds for any e, including very large integers. The input and output use integers. For e up to 954, [table.txt](table.txt) gives e, λ(e), number of minimum seeds. At e=954 the answer is 3 with 295 choices. The next time requires only two cells and has six choices. One pair at 955 is (−2,−1),(−1,−4). For e≥955 use the following rule.

* At e=9977 the blank suffices.
* At all other e, look for an exact entry in the fixed one-cell list or in one of the 22 one-cell progressions. On success λ=1, otherwise λ=2.
* In particular from e=106259 onward the answer is 1 exactly on residues

      2 3 13 14 19 26 27 31 36 42 43 62 66 68 71 88 89 91 92 95 103

  modulo 104, and 2 elsewhere. These residues have no shorter translational period. The last exception at 106258, residue 74, is realized by (7,7).

## 1. All coordinates and the large-time construction

Use the exhaustive, disjoint [two-site partition](../pair/PAIR.md). Each infinite reading determines its complete path, hence the initial colors on visited sites. Its unique minimal seed consists of the first visits that read black. Let A_m(e) count **distinct readings** with E=e and exactly m essential black sites. Any zero-parameter chart of entry t contributes z^t to the series for A_m. Each free parameter crossing a finite number a of marked intervals adds 104a to entry per unit. Include a factor 1/(1−z^{104a}) for it. When a single interval crosses two cuts, the two changes add. Disjointness is guaranteed by the chronological choice of the first and second sites and the disjoint point, ray and quadrant subdivisions. The [G rows](../pair/census.txt) record essential mass, base time t, two slopes a≥b≥0 in period units, and multiplicity. Omit a zero slope factor. The blank separately contributes z^9977.

| m | (0,0) | (1,0) | (2,0) | (3,0) | (4,0) | (5,0) | (1,1) | (2,1) | (2,2) | (3,2) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|2036|21|1|0|0|0|0|0|0|0|
|2|2274567|76535|5482|636|21|1|448|43|14|1|

For λ at most two, first test the blank, then A₁(e)>0, finally A₂(e)>0. In each residue mod 104 there is a two-site ray of slope 1 whose base entry is at most 2852. The largest first entry among the 104 selected rays is 2852. Thus every e≥2749 is attained by taking the corresponding ray and advancing by an integer number of its periods, since e>2852−104. The fixed charts cover every e from 955 to 2748. Exactly 359 earlier times pass none of the three tests.

[witnesses.txt](witnesses.txt) is an index made by the independent checker. Each row consists of m, d, residue (exact time for d=0), base time, two sites, axis, mask, cut. A zero placeholder fills the missing second site for m=1. The signed axes ±1,±2 refer to ±(x+y), ±(x−y), respectively. Increase the selected height by 4 per increment, holding the other coordinate fixed. Mask bits 1 and 2 indicate which sites to move. The entry change is 104d. One minimum-time representative for each residue and step suffices.

## 2. Counting at each exact time

The denominator periods all divide 6240=104·60. For e≥267794, every base time has passed. Each fixed term is zero, each ray term periodic, and each quadrant term affine on residue classes modulo 6240. The latter follows by writing the nonnegative solutions of ax+by=(e−t)/104 in the unique form given by the least nonnegative x modulo b/gcd(a,b), followed by integer steps. [query.py](query.py) uses this calculation. The count of minimum seeds is A_{λ(e)}(e) when λ(e)≤2. With minimality no unvisited black sites are possible.

The exact least eventual quasi-periods of A₁ and A₂ are 208 and 6240, valid from 106259 and 267794. The sum including the blank has the same period and start as A₂. For completeness, if there were another quasi-period, the coefficient sequences of the residue-class affine polynomials would have both periods, by uniqueness on every infinite common progression. Their greatest common divisor would also be a period. It suffices to test divisors of the proposed period. For a trial divisor d, check the second difference with step d on a whole cycle in the stable part. Necessity of its vanishing holds on every such cycle if d is eventually a quasi-period. Sufficiency for the finite check can also be seen by testing two cycles, since the second difference is affine on each original residue. The full period is guaranteed algebraically. For A₁ the first difference at step 208 is already zero beyond the stated start. An extra isolated term at the index just before each stated start makes that start sharp.

For A₂ the growth per 6240 steps has least period 208. It is positive except at residue 49 modulo 104. In that residue the eventual counts lie in {385,386,387,395,396,397}. Cumulatively the 506 quadrants give

    Σ_{e≤T} A₂(e) = (2839/129792) T² + O(T),

by adding their respective triangle areas 1/(2·104²ab). Rays contribute only O(T). All coefficients and period tests are checked by direct summation of geometric series in [verify.py](verify.py).

## 3. The remaining 359 indices

Given a mass cap m and a time e, enumerate every feasible prefix of length t=e+k, where k is a small chosen lookahead. At a first visit either color is possible and a black choice costs one unit. At a repeat the color is forced. For e>0 try each phase of W matching the final k bits but disagreeing at the bit just before them. At e=0 omit the latter test. These tests are exact because any earlier permanent start would have the same phase on the infinite overlap. Phase uniqueness follows from distinctness of the 104 length-20 words.

The remaining infinite word is now prescribed. Each future first-contact requirement must agree with the prefix board on a site already visited. Otherwise a required black cell adds a unit of initial mass. The following finite check is enough. Normalize projection f in the drift direction so that a period advances 4. The prefix lies in |f−f(P_t)|≤2t. For every phase the program checks that each footprint has |f|≤16 relative to its start. In addition the projection range is <16 as checked by the independent replay, so the fourth copy cannot meet a copy more than three places back. The translated lists of first contacts repeat from then on and all new sites read white. The verifier checks these facts by forming four copies literally. Thus one need only consider periods through the third copy and any further periods whose possible contact range meets the prefix. The costs counted are exactly the size of the unique minimal seed for each word. Different prefixes or different phases yield distinct words. There is no simulation cutoff used to infer that entry has happened.

Start at mass 3 on [targets.txt](targets.txt) and raise m only for those times not yet attained. [spectrum.cpp](spectrum.cpp) uses Cartesian coordinates, varying k and precomputed future contact lists. It outputs one row e, m, number of choices, one seed if positive. The last diagnostic line records m, k, visited prefix nodes, phases considered, white checks, newly solved times and last remaining time. [confirm.cpp](confirm.cpp) checks the entire range e=0,…,954 in a single tree, with a constant lookahead 7, diagonal coordinates, and literal forced continuations. It treats the proposed minima only as upper search caps, rejects any cheaper solution and compares every count. A cap that was too small could not supply a positive count. This independent run visits 1019246549 nodes and checks 297095160 continuations. The 359 finite witness seeds, 126 rays, 4274 fixed examples, the generating functions and the two-site threshold were also checked by Python in the [full replay](verified.txt).

## 4. Reproduction

All commands here are from this directory. Use C++17 and Python 3.10 or later with assertions enabled.

~~~text
python -B query.py 954 955 1000000000000000000000000000
python -B query.py --quick 106258 106362
python -B verify.py
c++ -std=c++17 -O3 -pthread spectrum.cpp -o spectrum
c++ -std=c++17 -O3 confirm.cpp -o confirm
python -B verify.py --full --replay ./spectrum --jobs 8
./confirm table.txt
~~~

The index of one- and two-site witnesses is regenerated by [the all-coordinate checker](../pair/PAIR.md). None of these finite enumerations proves the general highway conjecture.

