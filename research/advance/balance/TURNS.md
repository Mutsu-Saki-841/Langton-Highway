# A strict gap at 15

With the conventions of [MIDDLE.md](MIDDLE.md), on the full interval
```math
 \frac{693}{43}\le a\le\frac{661}{41}
```
the exact answer on genuine records is
```math
 b_{15}(a)=2921-160a.
```
For $a<661/41$ the supremum is infinite under every test of consistency on all subwords of length at most a fixed $s$. At $a=693/43$ the global value is $14723/43$. Thus length 15 differs from every other window length. The smallest possible global slope remains unknown.

The extra test is regular. The separation concerns bounded subword tests, with no lower bound against finite automata in general.

## An obstruction with two unbounded gaps

Use $P,U$ from [middle.py](middle.py) and $X,Y$ from [turns.py](turns.py). In this note $X,Y$ are unrelated to the shorter witnesses in verify.py. Slice indices start at 0. Set
```math
 \mathcal L=\{P[84:],X[41:]\},\qquad
 \mathcal R=\{P[:171],Y[:193]\}.
```
No physical word contains
```math
 L U^i P U^j R,\qquad i,j\ge0,\quad
 L\in\mathcal L,\quad R\in\mathcal R.
```

Write $F_h=U^h P U^h$. The turn of $P$ is a half-turn. Thus $F_h$ has exactly the same final position and heading as $P$ for every $h$. In coordinates $(u,v)=(x-y,x+y)$, $U$ advances $(4,0)$ without turning and reads in $[-2,8]\times[-1,9]$. The displacement of $P$ is $(18,20)$ with box $[-2,27]\times[-4,24]$. Every $F_h$ therefore stays in $u\ge-2$, since the returning copies reach no lower than $18+4-8=14$.

If $1\le i\le j$, it suffices to exclude $L F_i$. If $i>j$, it suffices to exclude $U F_j R$. For $i=0$ test $L P R$ or $L P U$ directly. Each of these finite cases fails. For the two families check $h<10$ directly. At $h=10$, the following pairs of adjacent visits have equal colors. Indices refer to the complete word in the first column. The coordinate $u$ is taken with origin at the start of $F_{10}$, with the ant there facing north.

| word | two visit indices | color | $u$ |
|---|---|---|---:|
| $P[84:] F_{10}$ | 0, 2328 | 0 | 18 |
| $X[41:] F_{10}$ | 0, 2332 | 0 | 18 |
| $U F_{10} P[:171]$ | 76, 2604 | 1 | 0 |
| $U F_{10} Y[:193]$ | 82, 2626 | 1 | $-4$ |

All four pairs lie on opposite sides of the central $P$. Replacing that central word by $F_{h-10}$ preserves the exterior positions and visits, and every newly inserted read satisfies $u\ge 40-2=38$. Neither endpoint of each collision is removed and no new intermediate visit can occur there. This proves the exclusions for all $h\ge10$.

## Finite inequalities and sharpness

Use the graph of [MIDDLE.md](MIDDLE.md) with the 2381 independently replayed forbidden words in [turns.txt](turns.txt) as its finite obstruction list. Add suffix marks for $\mathcal L$. Each mark activates a match for $U^*PU^*\mathcal R$. A first stage remembers prefixes of $U$ and $P$, repeating $U$ arbitrarily. A completed $P$ switches to the second stage, which repeats $U$ and rejects every completion from $\mathcal R$. All active matches are retained, including new ones at old returns. A finished $U$ resets just the current partial match. Matches that cannot continue are discarded. This is ordinary subset construction with a finite number of prefixes.

At slope $693/43$ the reachable product has 280,976 states and 454,756 edges. Initial and edge inequalities for $43D-693N_{15}$ prove the bound 14,723. The 809-letter $XU^3Y$ is physical and has $(N_{15},D)=(160,2921)$, attaining this bound. At slope $661/41$ the same word ties the last witness of [MIDDLE.md](MIDDLE.md). The two upper inequalities interpolate to the line through the common witness, proving the full interval.

Run from this folder, with Python 3.10 or newer.

~~~text
python -B middle.py
python -B turns.py
python -B middle.py 15 693/43
~~~

The second command checks the geometric test, recomputes the full product, verifies all inequalities and reproduces [turns-check.txt](turns-check.txt).
