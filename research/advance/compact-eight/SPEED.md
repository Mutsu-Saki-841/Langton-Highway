# Eight-window defects and the rate of escape

The argument uses no upper bound on active support and no large first-black-budget enumeration. It uses the [small record test](front_check.py), the [phase-55 check](../eight-general/front.py) and [speed.c](speed.c).

## 1. Finite-prefix theorem

Let the initial black set $S$ be finite. Write $P_j$ for the position just before reading letter $j$ and put
```math
R_1=\max_{z\in S\cup\{P_0\}}\|z-P_0\|_1,\qquad
L_T=\max_{0\le j\le T}\|P_j-P_0\|_1 .
```
Let $E$ be the first time the future reads a phase of $W^\infty$ forever, with $E=\infty$ allowed. Let $N_8(T)$ count all eight-letter windows contained in the first $T$ readings that are absent from $W^\infty$, counting overlaps.

**Theorem.** For every finite $T\le E$,
```math
 L_T\ \le\ R_1+\frac{T}{52}+48N_8(T)+39. \tag{1}
```

The standard word advances four units in the 1-norm every 104 steps. If $N_8(T)=o(T)$, either the trajectory has a standard tail with speed $1/26$, or
```math
\limsup_{T\to\infty} L_T/T\le1/52.
```
In particular the two cases are separated by a factor of two. A trajectory without entry and with $\liminf L_T/T\ge1/26$ must have $\liminf N_8(T)/T\ge1/2496$. The inequality excludes neither slow trajectories nor trajectories of positive eight-defect density.

## 2. A test between consecutive records

Consider one of the four projections $\pm x\pm y$, with origin translated to $P_0$. By a rotation take it to $s=x+y$. A record means the first hit of its level. Above level zero the incoming heading at records alternates between north and east, since the entering axis alternates with site parity. We mark the north arrivals at levels $r\ge R_1+7$. Their levels differ successively by two.

Any two successive marked arrivals are at least ten steps apart, **without any legality assumption**. Place a marked arrival at the origin at local time zero. All sites with $s\ge0$ are fresh white and the predecessor $(0,-1)$ has just been turned white. The first five letters are $00001$, reaching $(-1,0)$ at time 5. A black there takes the path to level $-2$ at time 6. A white there leads through $(-1,1),(0,1),(0,0)$ at times 6, 7, 8. Neither case can reach level 2 before time 10.

Call a marked record at time $\tau$ good for the chosen prefix if all of the following hold.

1. $25\le\tau$ and $\tau+102\le T$.
2. No bad eight-start lies in $[\tau-25,\tau+94]$.
3. No bad eight-start $j$ in the prefix has $s(P_j)\in[r-6,r-1]$.

At a good mark the small prehistory argument of [FRONTIER.md](FRONTIER.md) applies exactly. The local twenty-letter head is one of
```math
 U=00001000011110100001,\qquad V=00001111010000100001.
```
For $U$ the 62-letter head belongs to the list of 316 words computed by [front_check.py](front_check.py). Here are the two details needed for this finite-prefix version.

* The prehistory patch lies entirely in the levels $[r-6,r-1]$. It was initially white. During any pre-record visit to the patch each internal factor of length at most eight is a standard factor. In fact the eight-letter window starting there is legal by condition 3 and lies in the prefix by condition 1. This suffices even for a short fragment at the start or end of a visit. No legality elsewhere in the past is assumed.
* The single excluded matching head is phase 55. If its first 62 letters match, the first possible differing letters before position 93 are at offsets 63 and 81. For these differences [front.py](../eight-general/front.py) gives maximum legal lengths 65 and 101, with no exceptional branch. Thus 102 legal letters force a match through the first 93 letters. At phase 55 the last negative-level first visit in the standard prediction is at offset 81. The fresh half-plane then forces the standard prediction forever, independently of any later legality assumption. This would give $E\le\tau<T$, contradicting $T\le E$.

At a $V$ mark the next marked record is exactly ten steps later, at local position $(1,1)$ with heading north. Its own bit 5 is white, so if good it is of type $U$.

**Spacing test.** For consecutive good marks with no bad start between them, a direct $U,U$ pair costs at least 118 steps. A triple $U,V,U$ costs at least 208 steps. In the latter statement all three marks are good and neither intervening time interval has a bad start.

To verify this test, start from any of the 316 possible first $U$ heads, keeping the actual colours at visited sites. All their positions through the 62 reads have $s<2$. At an unvisited site allow white or black except where the starting record forces white. At a repeat site the previous flip forces the next letter. Each added letter must preserve the eight-window condition. Stop at the first hit of level 2, necessarily with heading north. In the direct case try matching each possible $U$ head there. In the triple case try $0000111101$ followed by each $U$ head, since the intervening $V$ contributes ten letters. A prefix tree shares these tests. There are no successful matches up to the following inclusive gaps from the first mark to level 2.

| At level 2 | Maximum gap tested | Search nodes | Reached level 2 | Prefix tree nodes |
|---|---:|---:|---:|---:|
| $U$ | 116 | 111,240 | 1,381 | 39,115 |
| $V$ followed by $U$ | 196 | 11,106,178,587 | 188,507,425 | 1,137,888,187 |

The gaps are even. The second row therefore gives at least 198 steps to $V$ and another ten to $U$.

For pruning, let $G(k,h,a)$ be an upper bound on the net rise of a path with at most $k$ moves, starting with heading $h$ and last seven letters $a$. Ignore the board but require eight-legality, final heading north and compatibility with the first eight letters at the proposed next mark. Allow stopping with gain zero when the latter requirements hold. Otherwise the stopping value is $-1000$. For positive $k$ take the maximum of the stopping value and
```math
 \Delta s(h') + G(k-1,h',a')
```
over the allowed next bits, where $h',a'$ are determined by that bit. The sentinel is below every feasible gain even after all allowed increments. A prefix at level $s$ with $s+G<2$ cannot reach a successful join. The grid half-width 300 exceeds the total 196+72 steps from the origin.

## 3. From spacing to the bound

Put $n=N_8(T)$. For this projection let $m$ be the number of marked arrivals through $T$ and $q$ the number that are not good.

* The first condition removes at most two initial and eleven final marks, since the first time is at least 7 and consecutive marks are separated by at least ten steps.
* For a bad start $j$ the second condition removes marks in the time interval $[j-94,j+25]$, at most twelve.
* For the same start the third condition removes marks in the six levels $s(P_j)+1,\ldots,s(P_j)+6$, at most three.

Hence $q\le13+15n$. The early and late omissions remove an initial and a terminal interval. Each bad start then removes at most two intervals of mark indices. Among the surviving runs make an extra cut in any intervening gap containing a bad start, using at most $n$ cuts. This leaves at most $g\le3n+1$ runs of successive good marks with no bad starts between them.

In a run containing $k$ marks and spanning $\Delta t$ steps the level increase satisfies
```math
 2(k-1)\le\Delta t/52+4.
```
Indeed discard an initial or terminal $V$ at a loss of at most two units each. Between consecutive remaining $U$ marks there is either a direct increase of 2 in at least 118 steps or an increase of 4 in at least 208 steps. The statement also holds for a singleton.

Summing over runs and including omitted marks gives
```math
 2(m-1)\le T/52+2q+6g-2\le T/52+30+48n.
```
If there is any marked arrival, the first level is at most $R_1+8$ and the maximum reached exceeds the last marked level by at most one. With no marked arrival the maximum is at most $R_1+7$. This proves (1) for each of the four projections, hence for their maximum.

## 4. A constraint on any nonstandard periodic candidate

Suppose an eight-legal periodic reading from finite support does not have a standard tail. Take a period $p$ with displacement $v=(a,b)$. Its heading is restored and $v\ne0$, because a nontrivial heading rotation would cancel the displacements after at most four copies of the period. That would keep the path bounded. Use a projection with increment $D=|a|+|b|$ in one period. Far from the initial seed, record times repeat up to translation by one period and all marked records are good. Indeed a level and the level $D$ above it have first hitting times differing by $p$ once both are above the first period.

There are $m=D/2$ marked records per period. Let $b_0$ of them have type $V$. A $V$ is isolated between two $U$ marks. Counting cyclically gives $m-2b_0$ direct pairs and $b_0$ triples joining successive $U$ marks, so
```math
 p\ge118(m-2b_0)+208b_0\ge 52D+14\mathbf1_{\{D\equiv2\pmod4\}}.
```
Here $D$ is a positive even integer because the heading returns. The [short-period test](PERIODS.md) additionally gives $p\ge236$ for every drift.

## 5. Reproduction

Run in this directory with a C11 compiler and Python 3.10 or later. Only the small record test is needed. There is no dependence on the large cost searches in frontier.c or turns.c.

~~~sh
python -B front_check.py heads.txt
python -B ../eight-general/front.py
cc -std=c11 -O3 speed.c -o speed
./speed heads.txt
~~~

The 316 sorted words, written in ASCII with one LF after each, have SHA-256
`636bd0debf9f9fe42e84faabfac7b6ccb7338daf60fd35340333303e8fe81653`. The Python generator checks this digest. The C test aborts on a complete join.

