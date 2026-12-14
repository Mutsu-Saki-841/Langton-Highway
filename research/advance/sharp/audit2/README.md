# Independent checks for the four affine bounds

The checks below found no counterexample to [AFFINE.md](../AFFINE.md). The files here use the previous [reverse automaton](../audit/reverse_dual.py), including its extraction of the literal $H$ and the central part of $Q$. They do not import gate.py, staircase.py or affine.py. They use only the standard library. Run with Python 3.10 or later.

~~~text
python -B geometry.py
python -B families.py
python -B charges.py
~~~

## 1. Two-ended test

[geometry.py](geometry.py) stores the color **before the first** and **after the last** visit to each site, in Cartesian coordinates. To extend the left end it actually undoes a step, moving back by the current heading, undoing the rotation and requiring the site's input color in the current fragment to equal the new visit's output. Extending the right end is the ordinary forward rule. The code does neither a rotation of a precomputed footprint nor a comparison of two precomputed visit arrays.

The common left suffix is verified by undoing the words $T_i[k:]$ for every $0\le k\le79$, then replaying $T_i[k:79]$ up to the common position. The two legs increase their endpoint heights by 2 or 7. The minimum height of all attachment sites relative to the joining endpoint is at least $-4$. After freezing one side, the same deletion rule is valid because the frozen reference height stays fixed and the other height increases. On the right the charge variable counts each $G$ exactly once, including after the left side stops.

With the original height margin and left priority on ties, the scan obtains 1204 open states, $16\le u\le30$, and 1960, 1187, 43, 25 visits in the one-sided completion searches at depths 0 through 3. As an independent sensitivity check, keeping one extra row and breaking ties to the right yields 1539 open states and 2572, 799, 50, 6 one-sided visits. Neither scan admits a second stop or an infinite one-sided continuation. Only one finite left leg is required. An infinite right leg would still force a first stop, since the selected lower endpoint always increases strictly. See [geometry-check.txt](geometry-check.txt).

## 2. Unbounded constructions

[families.py](families.py) projects the full Cartesian footprints to one-dimensional intervals. Write the local test word as $L A^k B$, with six standard copies before and after the turn included in $L,B$. The repeated block $A$ is $M$ in family I or $G$ in family II. Its displacement is positive on $x+y$ or $y$, respectively. The program computes the four overlap limits below by integer division.

* The prefix can reach only the first three copies.
* The suffix can reach only the last copy.
* A copy can reach only its immediately preceding or following copy.
* The prefix and suffix are disjoint for $k\ge3$.

In fact, let the first copy span $[a,b]$, let its displacement be $\delta$, let $l$ be the greatest prefix coordinate and let $r$ be the smallest suffix coordinate at $k=0$. The four respective bounds are the nonnegative parts of $1+\lfloor(l-a)/\delta\rfloor$, $\lfloor(b-r)/\delta\rfloor$, $\lfloor(b-a)/\delta\rfloor$ and $1+\lfloor(l-r)/\delta\rfloor$. For $k\ge3$ the next copy therefore sees exactly the same contacts with the preceding copy. The translated suffix sees the same last copy and no prefix. This proves that the checked increment of 5 or 11 in the first-black count persists for every subsequent insertion.

One boundary merits care. In family II the closed $y$ intervals of the last $G$ and the third outgoing $R$ have a common endpoint. In the south-facing frame with this $G$ starting at zero, its top row $y=8$ has $x=-6,-5$, while the third period has $x=-12,-11$ on that row. The complete footprint intersections with the next four $R$ copies have sizes 13, 0, 0, 0. Thus the claimed two-copy allowance is safe. Using three instead would suffice just by height and would also fit inside the original four-copy verification.

For the global separation, each bounding box is affine in the index once its parity is fixed. The test substitutes $i=2h+p$ and $j=i+s+2d$ for $h,d\ge0$ and $p=0,1$. It uses $s=1,2$ for distinct ordered pieces and $s=2,3$ when excluding the immediately incoming leg. After ordering the two intervals, it checks the constant is positive and the two linear coefficients are nonnegative. The smallest lower bounds on the gaps are as follows.

|Family|Two turns, height|Two legs, $u$|Turn then later leg, $u$|Leg then nonadjacent turn, height|
|---|---:|---:|---:|---:|
|I|246|6|3|251|
|II|347|6|3|370|

All comparisons with the infinite last leg use $u$, so replacing a finite final leg by the infinite ray preserves them. A leg consisting only of standard copies costs 14 at the start and no more. Consequently each later local piece contributes the tested cost less 14. In the window calculation, an insertion at the left of the repeated block affects no earlier window once the old repeated portion already contains 178 letters. The added cyclic profile for lengths $14,174,\ldots,179$ is $(1,28,28,28,28,28,28)$ or $(6,166,167,168,169,170,171)$.

The program additionally replays all five sharp examples and both growing families at $n=1,2,4,7$. It continues until the current standard copy's minimum forward coordinate exceeds the entire nonperiodic history, then checks four more periods. This gives an independent proof for each infinite continuation by separation, with no symmetric-difference computation. See [families-check.txt](families-check.txt).

## 3. Return charges and small budgets

[charges.py](charges.py) uses the arrival charge **from** the phase-16 hub with no interior visit to that hub. It obtains the best charge for each possible final vertex, verifies the Bellman equalities, then follows predecessor edges back to the hub. A partial recovery has a known charge $q$, and the next unprocessed vertex $i$ offers at most its arrival label in addition. Pruning on this sum uses no continuation potential. Recovering letters in this order directly produces the chronological word. All retained full returns and all positive incomplete excursions are compared as complete triples of word, charge and cost. The raw, rejected and positive counts agree at all four lengths.

For the small budgets the 104 standard vertices form a cycle with zero charges. They can be contracted since every standard phase is reachable from every other free of both costs. The remaining arcs that do not spend a bad 14-window form a directed acyclic graph. The program sorts all 69828 contracted vertices and checks that all 48124 free arcs fit this order. For each exact budget it passes once through the order, then transfers to the next layer at one of 21990 paid destinations. The resulting 80 maxima and both ratio comparisons agree with the original computation. See [charges-check.txt](charges-check.txt).

In the summation proof the positive incomplete part may serve as the first turn, because the common suffix survives every allowed truncation. A center has a nonpositive combined charge with the following leg when $2i+g\ge6$. Before a splitting return there are at most two unpaired ends, each costing at most $C$. The final infinite leg removes the second end in the terminal string. This argument uses the complete one-sided reading throughout.
