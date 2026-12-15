# Fresh diagonal records and small active support

This supplement studies the running cost, separately from the size of the initial seed. A standard tail is a cyclic shift of the infinite repetition of the 104-letter word $W$ in [frontier.c](frontier.c). Write $\mu(j)$ for the number of sites that are black before reading letter $j$ and are visited at some time $i\ge j$. This equals the number of distinct sites first read black in that suffix. A word is eight-legal if each length-eight factor occurs in $W^\infty$.

**Theorem.** For a finite seed, an eventually eight-legal trajectory with no standard tail has arbitrarily late times $j$ with $\mu(j)\ge 29$. Consequently $\mu(j)\le 28$ for all sufficiently large $j$ guarantees a standard tail, under the same legality condition.

The bound of 28 is a verified sufficient bound. It is not asserted to be optimal. The standard path itself has $\min\mu=11$ and $\max\mu=22$. The argument requires no bound on the return time to a black site.

## 1. The record section

The path is unbounded. If it visited only finitely many sites, choose a recurrent site of maximal $x+y$ among recurrent sites. All its late arrivals and departures would be from and to lower levels. The incoming axis at a site is fixed because both the coordinate sum parity and the axis alternate at each step. This forces the same turn at every late visit to that site, contrary to alternating colours.

Rotate the axes by a multiple of a quarter turn so that $s=x+y$ is unbounded above. At the first hits of successively higher levels the incoming axis alternates. Hence there are arbitrarily late strict records with incoming heading north. Translate such a record to the origin and give it local time 0. Choose it so far out that the initial seed, the starting position and every visit during the possibly illegal initial part are at levels $s<-6$. Take at least 25 preceding steps in the legal part. All sites with $s\ge0$ are white before step 0.

Before this arrival all positions have $s<0$. In particular the predecessor $(0,-1)$ was entered from the west, since its incoming axis must be horizontal. It was read black and flipped to white to turn north. Every earlier read at level $-1$ was white, since arrival from the west had to be followed by departure south.

A small check gives the only possibilities for the first twenty letters, indexed from zero,

~~~text
00001000011110100001
00001111010000100001
~~~

To reproduce this part, enumerate the legal twenty-letter futures with the white half-plane and white predecessor just described. For each, try prepending 17 letters under the pre-record conditions. On repeated visits require opposite colours. At a backward step the known incoming heading determines the preceding site by subtraction. A chosen preceding bit then uniquely determines the earlier incoming heading. The two lines survive without using the patch test below.

For the second line, the position at time 10 is $(1,1)$ with heading north. It is a new strict record and its own letter 5 is white. It therefore suffices to consider arbitrarily late records of the first type.

For this type, count the distinct sites first read black through letter 19. Starting at 0 the only such site is $(-1,-1)$. Starting at 9 they are
```math
(-1,1),\quad(-1,0),\quad(0,0),\quad(0,-1),\quad(-1,-1).
```
The only sites visited before 9 but absent from the interval $[9,20)$ are those at times $1,2,7$,
```math
 Q=\{(1,0),(1,-1),(0,1)\}.
```
Each has been read once, white. Let $k$ of these three be visited again at any future time. The next read there must be black. Every site first encountered at time 20 or later contributes identically to the two suffix costs. Thus
```math
\mu(9)=\mu(0)+4+k\ \ge\ \mu(0)+4. \tag{1}
```

**Record lemma.** At a record of the first type, $\mu(0)\le24$ forces a standard tail. Together with (1) this proves the theorem.

## 2. A necessary condition on the past

Let $P=\{(x,y):x,y\ge-3,\ x+y<0\}$, with 21 sites. Consider copies $P+(a,-a)$. They were entirely white initially and were not touched during the transient before legality holds. They do not have to be white at the record.

For one patch store a set of possible black masks whenever the ant is outside. Start with mask 0. From each mask try **every** possible entry from outside at a site and incoming heading compatible with the axis parity and with $s<0$ before arrival. There are six such entry ports. Replay the ant deterministically inside, recording masks just before reads with their sites and incoming headings. Discard a branch when its word inside the patch ceases to have legal eight-windows. For initial fragments shorter than eight require them to begin some legal eight-letter word, which holds for all fragments of the actual infinite legal part. When an exit still has $s<0$, add the resulting mask to the outside set. Iterate until closed.

This is an overestimate. In particular no agreement of consecutive outside excursions is imposed. Every real inside visit before the record is included, by induction over successive entrances into the patch. The outside set contains 262,364 masks. An unresolved internal run would abort the calculation.

For each candidate 62-letter future try prepending 25 letters. At each backward cut the earliest colours in the known interval are the colours required at that cut on the sites read in the interval. Check every translated patch containing the ant at the cut. Some recorded mask in the corresponding site and heading view must agree with these required colours inside the patch. The program tests all completions of the unspecified bits. Heading parity is unchanged under these translations. The check is necessary at each cut even though it allows different compatible pasts at different cuts.

## 3. Closing the future

There are 7,242 initial 62-letter futures with letter 5 white, before testing the past. One is a standard factor, of phase 55. It forces a standard tail by the [62-letter record lemma](../eight-general/RETURNS.md) and its [small verification](../eight-general/front.py). The backward check on the others visits 24,759 nodes, leaving 316 possible future words. From here discard all past constraints except the known white sites at the record. This can only enlarge the set to check.

Continue each surviving future whose first-black cost is at most 24. Use the colour from the last flip at a repeat visit. At a first visit allow white, or black if the site was not known white at the record, charging one unit for the latter choice. Enforce the next eight-window on every step. This enumerates all legal continuations within the cost.

A branch closes after seven copies of $W$ at a phase-zero boundary if both of the following conditions hold.

* In the frame of that boundary with the ant facing north, all positions read since the record before those seven copies have $-x+y<-20$.
* There are at most eleven units left for first black reads.

The [remote perturbation lemma](../eight-general/README.md) applies from the record. With at most ten units the only infinite continuation is $W^\infty$. With eleven the other possibilities are $W^k D W^\infty$ where $D=W[:14]$. In either case the branch can only have standard tails. The depth guard 2,048 is a failure condition. Every path that did not close ran out of valid successors before this guard.

## 4. Reproduction

The reference program needs a C11 compiler and no input files. In this directory run

~~~sh
cc -O3 -std=c11 frontier.c -o frontier
./frontier 24
~~~

For a faster run, [blocks.py](blocks.py) generates optional C specialisations of the forced parts of the eight-window automaton. Run all four parts. They may be run concurrently or in any order.

~~~sh
python -B blocks.py .
cc -O3 -std=c11 -DUSE_BLOCKS frontier.c -o fast
./fast 24 0 4
./fast 24 1 4
./fast 24 2 4
./fast 24 3 4
~~~

All parts independently generate the same preceding tests and length-82 prefixes. Number these prefixes from zero in depth-first order and assign them by index modulo the number of parts. Only part zero counts nodes of length 62 to 81. The word length, site arrays and cost are restored by backtracking. The precomputed grid contains the whole search since the moving axes alternate, an interval of 2,048 steps can move by at most 1,024 in either coordinate, and 64 additional cells on each side suffice for all short backward and patch checks.

The automaton has 14 seven-letter states with two next letters. Each choice at such a state is followed by a forced chain ending at another branching state. Including the initial choice these chains have lengths at most seven. Each generated test checks the required initial colours on first visits within the chain and alternating colours on repeats, and charges only first black reads at previously unknown sites. It then writes the net colours and moves to the next state. Intermediate nodes are counted, including the proper prefixes before a failed read. A run through this code starts after the split and below length 720 only. It cannot cross the first possible seven-period test at length 728. For a short comparison run use budget 16 with either version. Both give 367,802,808 visits, 19 closures, minimum closing cost 13 and maximum length 892.

**Reference counts.**

The 6,449 tasks have 1,613,239,800,741 forward nodes and 105,286 closures in total. The smallest closing cost is 13 and the greatest length is 1,521. No branch reaches the depth guard. The four accelerated runs print

~~~text
budget=24 part=0/4 assigned=1613 visits=368415861090 closed=23496 mincost=15 depth=1521 unresolved=0
budget=24 part=1/4 assigned=1612 visits=334550858076 closed=22839 mincost=13 depth=1519 unresolved=0
budget=24 part=2/4 assigned=1612 visits=404652546379 closed=26302 mincost=15 depth=1521 unresolved=0
budget=24 part=3/4 assigned=1612 visits=505620535196 closed=32649 mincost=15 depth=1521 unresolved=0
~~~

A separate ungrouped search through cost 23 used 6,446 tasks, 573,316,315,733 nodes and reached length 1,511 with no unresolved branch. It is a lower-budget cross-check. To repeat the small prehistory calculations in a different language, run `python -B front_check.py`. The large search and the proof do not read data from that script.

## 5. A compactness consequence for running budgets

Let $X_m$ consist of all infinite physical eight-legal readings with $\mu(j)\le m$ at every time. Physicality means alternating reads at successive visits to any site. It is sufficient by setting initial colours to first reads, using a finite seed since $\mu(0)\le m$. The spaces are closed in the product topology because violations of each requirement have finite witnesses. They are compact and forward shift invariant. Write $V_m$ for their subspaces of eventually standard readings and take negative budgets to give the empty set.

**Derived sets.** The non-isolated points of $V_m$, taken in the space itself, form exactly $V_{m-11}$. In particular $V_m$ is empty for $m<22$. For $m\ge22$ it takes exactly $\lfloor(m-22)/11\rfloor+1$ successive removals of isolated points to empty it.

For the upper inclusion, a limit of distinct readings in $X_m$ belongs to $X_{m-1}$. At any fixed cut, every first black site of the limiting suffix is exposed by a finite prefix. A far enough first difference is at a fresh site relative to this cut with predicted white and actual black. It needs at least one more first black site. If the limit has a standard tail the charge is at least eleven by the remote perturbation lemma. Indeed the first difference may be taken arbitrarily far along that tail, beyond all pre-tail contacts and at a boundary satisfying the clearance test. Apply this at every fixed cut.

For the converse, insert $D$ at arbitrarily late phase-zero boundaries of a word of $V_{m-11}$. Choose the insertion so that the previous seven copies of $W$ are clear of earlier contacts as above. The perturbation lemma constructs the distinct eight-legal continuations. Every cut before those seven periods acquires at most eleven extra first black sites. For later cuts replay $W^7 D W^\infty$, whose suffix costs are at most 33. Here $m\ge33$ since $V_{m-11}$ is nonempty. All these readings thus lie in $V_m$ and converge to the chosen word. The standard maximum of 22 and this maximum of 33 can both be checked with five periods after the last join. Indeed every standard black read has a preceding read within 116 steps on the two-sided standard path, as verified by [escape.py](escape.py). The maximum is over all phases and all cuts before the join. This proves the formula. It establishes a threshold of 33 for non-isolated points in $V_m$ without assuming that $V_m$ is closed.

**Finiteness and eventual periodicity.** The theorem gives $X_{28}=V_{28}$. Any accumulation point of $X_{29}$ would first belong to $X_{28}$ and then, by the stronger eleven-site charge, to $X_{18}$. This last space is empty, because all its words must be eventually standard but the standard running cost reaches 22. Compactness implies that $X_{29}$ is finite. In particular $X_{28}$ has a uniform entry time bound independent of seed diameter.

Every word of $X_{30}$ is eventually periodic. Otherwise all its shifts are distinct, with every limit of late shifts in the finite set $X_{29}$. A one-sided word on a finite alphabet whose set of such limits is finite is eventually periodic. Choose a length $k$ distinguishing those limits by their $k$-prefixes. Every sufficiently late length $(k+1)$ factor must occur as a prefix of a limit, by compactness. Hence its length $k$ prefix determines the next bit, and the finite sequence of possible length $k$ states evolves deterministically.

Finiteness at 29 or eventual periodicity at 30 alone does not identify every periodic orbit there with the standard one.


## 6. Geometry at the next three budgets

Let $U$ denote the first type of record. If the active cost is eventually at most $M\in\{29,30,31\}$ on a nonstandard trajectory, then every sufficiently late $U$ satisfies
```math
 25\le\mu(0)\le M-4,\qquad k\le M-29.
```
At least $32-M$ sites of $Q$ are never visited again. This conclusion applies even without a period.

**Consequences for a translating period.** For a nonstandard eight-legal period $p$ from finite support let the displacement be $v$ and $D=\|v\|_1$. The [speed inequality](SPEED.md) gives
```math
 p\ge 52D+14\mathbf1_{\{D\equiv2\pmod 4\}}.
```
In particular the previous and next copies of the chosen mark are more than 25 steps away. The following small extra test shows that

* if $M\le31$, then $D\ge4$,
* if $M\le30$, then $D\ge6$ and $p\ge326$.

Here and below the period is taken wholly in the periodic tail. Take any rotated frame with $x+y$ increasing over a period. The north arrivals at new strict levels include marks of type $U$ arbitrarily late, and the mark one period later is also of type $U$. This holds even if $x+y$ does not maximise the drift. For each of the 316 heads enumerate **all** allowed 25-letter histories in Section 2. On $[-25,62)$ the intersection $A$ of the sets of visited sites over all 4,375 pairs has 19 sites. For any $q\in Q$ with $q-v\in A$ the copy of this interval at time $p$ forces a revisit of $q$. Thus $k\ge |Q\cap(A+v)|$ in the chosen frame.

The table starts with a drift normalised by quarter turns into $a\ge0,b>0$. Its second column chooses a further quarter turn if helpful. These rotated vectors still have positive coordinate sum. The last column is the intersection count computed by [front_check.py](front_check.py).

| $(a,b)$ | Drift in the frame of the test | Forced returns |
|---|---|---:|
| $(0,2)$ | $(2,0)$ | 3 |
| $(1,1)$ | $(1,1)$ | 3 |
| $(0,4)$ | $(4,0)$ | 2 |
| $(1,3)$ | $(3,-1)$ | 2 |
| $(2,2)$ | $(2,2)$ | 3 |
| $(3,1)$ | $(3,1)$ | 2 |

Since $D$ is positive and even these six cases give the two assertions. [PERIODS.md](PERIODS.md) gives the independent bound $p\ge236$ without a cost restriction.

**Net black population.** In the same situation put $G=\#0-\#1$ in one period. Then
```math
4\mid G,\qquad
 G\ \ge\ (32-M)\left(
 \left\lceil\frac{|a+b|}{4}\right\rceil+
 \left\lceil\frac{|a-b|}{4}\right\rceil\right).
```
This budget-dependent estimate can be combined with the general bound $G\ge2\max(|a|,|b|)$ discussed in [SECTIONS.md](SECTIONS.md).

Indeed each late black read has a previous white read at its site. The trajectory translates to infinity and the initial black set is finite. Equivalently, on the two-sided extension of the period any site has a first visit and its colour is white, by translating forward beyond the seed. Pair each black read with the preceding white read at that site. The pairing is translation invariant, so $G$ counts unpaired white reads per period, exactly those with no later visit. Divisibility by four is the heading condition.

For each of the two diagonal directions with positive drift, choosing the sign to make the drift positive and omitting a zero drift, there are half as many north marks as the drift over a period. At least half of these marks have type $U$ as the other type cannot repeat consecutively. The two different frames use different incoming headings, so the corresponding $U$ starts are distinct. The word $U$ cannot overlap itself at shifts 1 through 6, by direct inspection. Thus the triples of white reads at offsets $1,2,7$ are disjoint even modulo the period. Each triple contributes at least $32-M$ unpaired reads.

