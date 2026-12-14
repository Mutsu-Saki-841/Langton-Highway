# The defect maximum at unrestricted positions

Use the north-facing frame, black 1, white 0 and pre-turn position P_t. For the word W and the definition of the defect count see [NORMAL.md](../normal/NORMAL.md). For a window r≥1 put

    H_m(r) = sup { N_r(S) : S ⊂ Z², |S| ≤ m }.

There is no bound on coordinates or diameter. Labels A, B, C, D, F in this note abbreviate the following actual initial sets. Write v=(−2,−2).

| label | sites | E at n=0 | clear cut | lengths that grow |
|---|---|---:|---:|---|
| A | (7,7) | 106258 | — | — |
| B(n) | (−77,−58)+nv | 75309 | 36 | 3105, 3192 |
| C | (−36,−11), (−2,−58) | 267793 | — | — |
| D(n) | (7,19), (−107,−88)+nv | 262459 | 126 | 2465, 4665, 4752 |
| F(n) | {(−77,−55),(−56,−69)}+nv | 74145 | 38 | 1324, 2048, 2414, 2708, 3165 |

All lengths in the last column gain 104n. Every omitted finite maximal match keeps its original length. The matching histogram at length 20 and the counts for r=5,…,19 are in [profiles.json](profiles.json). [make.py](make.py) derives these from scratch by physical simulation and an infinite-tail check. At r≥20 the count for any of the three rays equals

    E(0) + 104np − Σ_fixed (L−r+1)₊ − Σ_growing (L+104n−r+1)₊ ,

where p is the number of growing matches and all L are base lengths. For the two points set p=0. The blank entry is 9977.

## Sharp answer and every maximizer

For r≤4 every binary word is legal. For r≥5 the blank is the only mass-zero possibility, and

| mass bound | r | maximum | all maximizers |
|---:|---|---:|---|
| 1 | 5…18624 | N_r(A) | A |
| 1 | 18624…∞ | 69010+2r | B(n), n ≥ ⌈(r−3106)/104⌉ |
| 2 | 5…5739 | N_r(C) | C |
| 2 | 5740…94046 | 250574+3r | D(n), n ≥ ⌈(r−2466)/104⌉ |
| 2 | 94047…∞ | 62481+5r | F(n), n ≥ ⌈(r−1325)/104⌉ |
| ≥3 | all r≥5 | unbounded | already so among eventual highways |

At 18624 take both rows. The count at the fixed point A reaches its entry value at r=99 and C at r=975. Their respective largest finite matches have lengths 98,974. The first blank plateau is at 72. The growing rays listed as optimal have already passed every fixed match length in their optimal ranges. The equality threshold in n comes from saturating **every** growing match. If even the shortest falls short, the count is strictly smaller. The tie at 18624 follows from 106258=69010+2·18624. The two mass-two changes have no integer ties. All answers at positive finite r and m≤2 are attained. These statements remain true for exactly m black sites, since at r≥5 the three finite maxima strictly increase with mass.

Examples of the three finite columns are

| r | H₀ | H₁ | H₂ |
|---:|---:|---:|---:|
| 5 | 199 | 2850 | 7501 |
| 9 | 3794 | 46989 | 122604 |
| 10 | 4542 | 56163 | 146154 |
| 14 | 6862 | 81215 | 209675 |
| 21 | 8634 | 96870 | 246479 |
| 104 | 9977 | 106258 | 266614 |

For N≥0 let μ_r(N) minimize the number of initial black sites needed to have at least N bad starts in some **finite** prefix. Each start eventually has its entire window in a prefix. Conversely each defect seen in a prefix persists in the infinite word. Thus μ_r(N) for r≥5 is the number of strict inequalities N>H_j(r), j=0,1,2. This includes N=0. For r≤4 only N=0 is possible. In particular [Ke's ten-letter target](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/defect_synthesis/paper/main.tex#L359-L379) has the three jumps 4543, 56164, 146155. His work treats effective semilinearity for each fixed target and supplies a six-cell construction. Our mass-three upper bound uses [imfinn's wave](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md) with the exact count [proved here](../wave/README.md). Its five-letter count is 2748+63j, so all r≥5 diverge with j. The [two-cell convergence theorem](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/paper/TWO_BLACK_CELLS_REVISED.md) is also prior work. We give a separate partition with explicit counts and independent checks.

## 1. From two sites to finitely many parameter charts

A black cell not visited makes no difference. Conversely the reading reconstructs every position and the initial color there from its first visit. Thus each infinite reading has exactly one minimal seed. Among seeds of size at most two, we can work with the blank and the cases where all sites are read.

The independent [coverage proof and full coordinate table](../pair-audit/COVER.md) treat the chronological choice of cells. Start with the 2036 first visits of the blank walk before T=13097 and the 22 first visits in the next 104 steps. Each of the latter has an independent nonnegative delay n in full periods. At a fixed first site p, select the second from later first visits of the one-site walk. That walk has a checked phase-zero boundary U followed by 22 first-visit rays. For a delayed first site a clear cut c at height −x−y separates the two sides and a four-level band. The levels in [c,c+3] have n+1 images. The first site has height at least c+13, so comparison with it is preserved even within a crossing by the drawdown bound 9. A cell in the band gets an extension j, 0≤j≤n. Its two independent parameters are n−j and j. No terminal ray meets the band.

Before subdivision this gives 1883320 points, 70819 rays, 506 quadrants, in disjoint union. In a ray the Q record (j,c) separates parameters 0 through j−1 as points and expands a clear cut at j for the remaining ray. In a quadrant (k,c,d) separates the translated quadrant based at (k,k), which has the two clear cuts, and 2k disjoint rays. The first k rays have first coordinate i<k and arbitrary second coordinate. The next k have second coordinate j<k and first coordinate at least k. Consume their Q records in that order. There is no assumed bound on the two parameters. The largest k used is 32 and the largest finite ray split j is 46. Every parameter in every piece now expands an outward gap. The proof in [NORMAL.md](../normal/NORMAL.md), Sections 1, 2 and 4, only needs the clear cuts for expansion. No theorem on 9-legal attraction is required.

| essential sites | points | rays | quadrants |
|---:|---:|---:|---:|
| 1 | 2036 | 22 | 0 |
| 2 | 2274567 | 82675 | 506 |

## 2. Finite checks at a base

The two C++17 programs share neither source files nor trace data. The generator walks in Cartesian coordinates and uses a direct 20-bit table. The verifier walks in sum and difference coordinates and builds a suffix automaton from the 104 rotations. Phase-zero W has displacement δ and projection f(z)=δ·z/2 with relative footprint in [0,10] and increment 4. A base can be closed after three or more correctly read phase-zero copies when all earlier visits and seed sites lie strictly below the final boundary. Each subsequent copy meets at most its two immediate predecessors and fresh white cells. The third copy is already free from older copies. To see why the immediately preceding copies give the required next colors, replay the word on its own repeated footprint. At each site all reads must alternate, and from the third copy all first-time contacts have bit zero. This is included in the Python highway tests. The generator uses three copies and the checker four. The parent test has a further margin. At U+104 it uses eight copies and distances strictly greater than 24. A failed closure, exceeded array guard, or incomplete traversal is an error.

A mark at start i+2 of a bad 21-window is emitted when its last bit t=i+20 arrives. The indicator for a mark is that the longest legal suffix after this read has length below 21. In particular the first successful extension from length 19 to 20 still gives a mark. If a previous legal suffix of length L≥20 fails to extend, its finite maximal match ends immediately before t. The marked piece ending at t−18 lies inside this match whenever it crosses a cut. For a noninitial maximal match beginning at a, the preceding failed window starts at a−1 so its mark is at a+1. The initial piece starts at zero. A change of side therefore assigns this match to the crossing, and each active parameter contributes 104 times its extension to that match. When a match crosses both cuts, count it once for the defect envelope, but once **per cut** for the entry slopes. The last infinite match gives E by its starting position. This also equals one plus the last defective 21-start, or zero with none.

For r=5,…,19 direct counts do not depend on the parameters. For r≥20 let J be the set of matches meeting at least one expandable cut, and let h=|J|, b=E−Σ_{i in J}(L_i+1). By taking every parameter sufficiently large, the maximum within this chart equals

    Y(r)=b+hr−Σ_{i outside J}(L_i−r+1)₊ .

This is an upper bound because the contribution of each expanded match never exceeds its saturation value. All can saturate simultaneously. It is concave and piecewise affine with integer knots L_i+1.

## 3. Certification for all lengths at once

The generator keeps a list of curves under pointwise domination. [check.cpp](check.cpp) **ignores** the proposed maxima in the file. It computes the two fixed profiles from their seeds and tests every chart against the bounds in the first table. For r≥20 the bound is concave on each of the stated intervals. On intervals between consecutive candidate knots an affine candidate lies below the bound if it does so at both ends. Split at both sides of every integer change of case. At the end also check the final slope. Strict endpoint comparison implies strict inequality throughout that piece. The line b+hr often suffices for a strict test. Short counts are checked individually. The only charts touching the respective bounds are the five listed in [independent.txt](independent.txt). Profiles and parameter thresholds are independently recomputed in Python. The one-site bounds are strictly below the two-site bounds, including the blank where applicable.

The complete transcript [census.txt](census.txt) stores parent rows P, diagnostics R, integer subdivisions Q, short optima S, nondominated curves C, entry groups G and a final OK. Each P includes the time, Cartesian first site, E, U, c, five type counts, and an FNV-1a digest. The checker reconstructs the actual lists, so coverage does not rely on hash collision resistance. Its 144757 grouped coefficients G are the input to [the entry-time distribution and prescribed-time problem](../spectrum/SPECTRUM.md). Optional outputs include exact-time witnesses and [fixed statistics](fixed.txt) grouped by exact radius. For R rows the columns are R, mass, radius, count, sum E, sums N₅ through N₁₉, counts N₅=E through N₁₉=E, largest finite match, and one witness (four coordinates, zero placeholders for a missing site). L rows give mass, radius, length, total multiplicity, number of charts with that maximum. A maximum coded 0 denotes absence of a match of length at least 20. Only zero-dimensional charts are included.

## 4. Running

From this directory, with C++17 and Python 3.10 or later, assertions enabled. Replace 8 by a suitable worker count. The total work of the two large runs is 60465921657 and 60603438933 simulated steps respectively. It includes repeated base tests and trial cuts. The step counts differ intentionally.

~~~text
python -B extrema.py 10 146155
python -B extrema.py 94047
python -B make.py
python -B verify.py
c++ -std=c++17 -O3 -pthread pair.cpp -o pair
c++ -std=c++17 -O3 -pthread check.cpp -o check
./pair fresh.txt 8
./check census.txt 8 new-witnesses.txt new-fixed.txt
~~~

Compare fresh.txt with census.txt. Compare the checker output, new-witnesses.txt and new-fixed.txt as text with independent.txt, ../spectrum/witnesses.txt and fixed.txt respectively. File order is deterministic. Use a 64-bit target. The worker grid is about 16 MiB per worker before auxiliary data. The proof is computer-assisted. The C++ enumerations and envelopes have not been proved in Lean.

