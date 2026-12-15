# Excluding short nonstandard periods

**Theorem.** If a periodic word from a finite seed is eight-legal without being a phase of $W^\infty$, then every period $p$ is at least 236. Neither the initial population nor the number of black sites needed by a suffix is bounded here. The same restriction applies to an eventually periodic nonstandard tail.

This supplements the period inequality in [SPEED.md](SPEED.md). Only that small record test and the finite program below are needed. In particular, there is no dependence on the large search in [FRONTIER.md](FRONTIER.md).

## Which drift vectors need testing?

Suppose $p<236$. In one period the heading returns, the displacement $v$ is nonzero, and $p$ and $D=\|v\|_1$ are even. The [period inequality](SPEED.md) gives
```math
118\le p\le234,\qquad D\in\{2,4\}.
```
Rotate the coordinates so $v=(a,b)$ with $a\ge0$ and $b>0$. This leaves six cases. Consider the projection $s=x+y$ and the north-facing strict records sufficiently far beyond the original seed. The marked records repeat by translation by $v$ and time shift $p$. There are $D/2$ marks per period. Their types $U,V$ are defined in [SPEED.md](SPEED.md).

* If $D=2$ the unique mark is $U$, since $V$ must be followed by $U$.
* If $D=4$ two marks of type $U$ would take at least $2\cdot118=236$ steps. The marks are $U,V$ in cyclic order. The $V$ occurs ten steps before the following $U$.

Place a sufficiently late $U$ at the origin, time zero, heading north. The next translate of this mark is at position $v$, time $p$, with the same heading. The first hit of $s=2$ is at time $p$ or $p-10$, respectively.

## Two finite lists

Each $U$ has one of the 316 possible 62-letter heads in the record test. At the mark at time $p$ the same head must recur. Use the same backwards test as in [FRONTIER.md](FRONTIER.md) to list all 45-letter histories before that head. The mark is taken far enough into the periodic trajectory that this entire history is legal and every tested patch was initially white. The list consists of 78,334 pairs, each with a head index and a word to be read on $[p-45,p)$. The two prescribed pieces on $[0,62)$ and $[p-45,p)$ are disjoint since $p\ge118$.

The generator writes the heads in ascending order, indexed from zero. The second file has one decimal index, a space and the 45 letters per row. The order is ascending on the two keys, with LF after every row. The SHA-256 digests are

* heads, `636bd0debf9f9fe42e84faabfac7b6ccb7338daf60fd35340333303e8fe81653`
* pairs, `60191504ca1c4e8af20695ff364e0d1f777cc6a2a7815ce409d4cb49b83df2f3`

## Searching the middle interval

Fix a drift and a head. For each of its permitted suffixes, start at $v$ with heading north and run the 45 moves backwards. When $D=4$, require the last ten letters to be $0000111101$. Discard a suffix that reaches level 2 or higher before the prescribed first time. Record its starting position and heading and allow every seven-bit state that makes the windows across this join legal. These form target states.

From those targets compute distances backwards on triples of position, heading and last seven letters. The current heading fixes the preceding site. The low bit of the seven-bit state gives the last turn and therefore the preceding heading. Try both possible oldest bits of the preceding seven-bit state and test the resulting eight-window. Require every preceding site to have level below 2. A breadth-first search to depth $234-45-62$ gives lower bounds on the number of moves needed to reach some target, since colours were ignored.

For the forward enumeration keep on each visited site $z$ its first colour $F(z)$ and current colour $C(z)$. At first visits require white on $s\ge0$ and on $(0,-1)$. At other first visits allow either colour. Repeats are forced by the last flip. Check every eight-window and stay below level 2 before reaching a target.

A second necessary test counts disagreements. For any $z$ with $F(z-v)$ defined, the colour at $z$ at the end of the period must equal $F(z-v)$. Indeed the next period's first visit to $z$ is the translated first visit to $z-v$. Count such sites where the current colour is known and wrong. An unvisited site with prescribed initial white has known colour too. Omit the union of all sites touched by any of the candidate 45-letter suffixes, so every counted disagreement must be resolved by a distinct remaining read before the suffix. A single step at $z$ can change the count only through $z$ and $z+v$.

At a cut $t$ there are at most $234-45-t$ moves left before the suffix. Discard the branch when either the distance or the disagreement count exceeds this number. When both are zero, explicitly try each compatible suffix at this target, checking colours and the language. Also continue the middle search when there is room, since a longer period might join later.

For a full candidate the following additional test is valid. At any site $q$ visited in this period, increase $k$ from 1 until the colour at $q+kv$ at the end of this period is known. This always happens since the projection increases. In copies $1,\ldots,k-1$ of the period the site cannot be touched, because the corresponding sites $q+(k-1)v,\ldots,q+v$ were not visited in the first copy. In copy $k$ the first read must therefore have that known colour. It must also equal $F(q)$.

All these tests are necessary. The computation only needs to show that no candidate passes them. The forward and reverse grids have half-width 172. Alternating axes bound each coordinate of the forward path by 117, and similarly the reverse search stays within $4+\lceil(45+127)/2\rceil$. For the colour test each component of $v$ is nonnegative. While the sum of coordinates stays negative neither coordinate can exceed 117, and the next step adds at most 4. In the initial count after 62 reads only translates of sites with both coordinates bounded by 31 can contribute. All lie inside the scanned band of 50 rows on each side.

## Reproduction

Run the [spacing check](SPEED.md) first. In this directory the additional commands are

~~~sh
python -B front_check.py heads.txt past.txt
cc -O3 -std=c11 periods.c -o periods
./periods heads.txt past.txt
~~~

Each row counts the surviving suffix pairs, reverse states summed over heads, forward nodes, possible join cuts with zero disagreements, suffixes tried there and physically matching suffixes. The program aborts on a successful period.

~~~text
drift=(0,2) pairs=78334 states=75503036 nodes=7036688731 candidates=0 tested=0 physical=0 periods=0
drift=(1,1) pairs=78334 states=75503036 nodes=4302566551 candidates=0 tested=0 physical=0 periods=0
drift=(0,4) pairs=6229 states=12436683 nodes=914027653 candidates=99305 tested=220440 physical=0 periods=0
drift=(1,3) pairs=6229 states=12436683 nodes=967434440 candidates=0 tested=0 physical=0 periods=0
drift=(2,2) pairs=6229 states=12436683 nodes=856128327 candidates=0 tested=0 physical=0 periods=0
drift=(3,1) pairs=6229 states=12436683 nodes=1024010759 candidates=0 tested=0 physical=0 periods=0
~~~

No physically matching suffix is found, even before the last translated-colour test. The decisive rejections occur at the earlier necessary tests.

