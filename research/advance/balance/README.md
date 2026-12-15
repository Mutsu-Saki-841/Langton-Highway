# The sharp joint penalty for lengths 9 through 12

Start facing north at the origin of the square lattice. A white read is 0, leading to a right turn. A black read is 1, leading to a left turn. Flip and move. For a finite record $s$ let $N_k$ count the starts of nonstandard $k$-blocks wholly inside the record, with overlapping starts counted separately. Use the cyclic word $W$ specified in [verify.py](verify.py). A record is physical if each site's requested colors alternate. This condition is sufficient by putting a black cell exactly at each black first read.

Define $D=3|s|-26(\#0-\#1)$. For nonnegative real penalties $c_9,c_{10},c_{11},c_{12}$ put
```math
 S=c_9+c_{10}+c_{11}+c_{12},\qquad
 L=c_9+2c_{10}+3c_{11}+4c_{12}.
```
The least constant $b$ in $D\le b+\sum_{j=9}^{12} c_j N_j$ over **all physical finite records** is exactly
```math
 b(c)=\begin{cases}
 +\infty,&2L<227,\\
 \max(322,436-L,380-2S),&2L\ge227 .
 \end{cases}
```
There are no assumptions on the rest of the trajectory or the number of initial black sites. This refines [the four fixed-intercept constants](../local/DEFICIT.md) and compares to [Ke's local-factor bounds](https://www.kehao.me/papers/langtons-ant-factors/). The 90-letter witness for 322 already appears in Ke's work.

| Only nonzero penalty | least slope at any finite intercept | least intercept there | least slope at intercept 322 |
|---|---:|---:|---:|
| $c_9$ | $227/2$ | $645/2$ | 114 |
| $c_{10}$ | $227/4$ | $645/2$ | 57 |
| $c_{11}$ | $227/6$ | $645/2$ | 38 |
| $c_{12}$ | $227/8$ | $1293/4$ | 29 |

## Necessity

Replaying the words $X,Y,Z$ from the verifier gives
```math
 \begin{array}{c|r|r|rrrr}
 & |s| &D& N_9&N_{10}&N_{11}&N_{12}\\ \hline
 X&90&322&0&0&0&0\\
 Y&232&436&1&2&3&4\\
 Z=X11&92&380&2&2&2&2 .
 \end{array}
```
Here $X11$ means append the two bits 11. These give the three lower bounds on $b$.

For the remaining inequality take the 171-letter word $C$ in the verifier. In $(u,v)=(y-x,-x-y)$ coordinates, the word $W$ advances $(4,0)$ with heading unchanged, and $C$ advances $(11,5)$ with a counterclockwise quarter-turn. Their respective read boxes are $[0,10]\times[-3,7]$ and $[0,17]\times[-5,11]$. Set $n_j=10+10j$ and $M_j=W^{n_j}C$ for $j\ge0$. Put $L_j=4n_j+11=51+40j$. In the frame of its beginning, $M_j$ reads in $[0,L_j+6]\times[-5,11]$.

With $4h+r>0$ and $0\le r<4$, the origin of $M_{j+4h+r}$ in the frame of $M_j$ and its axes rotated through $r$ quarter-turns are given by
```math
\begin{array}{c|rr}
r&u&v\\\hline
0&-80h&-80h\\
1&L_j+80h&5-80h\\
2&L_j+80h-5&L_j+45+80h\\
3&-85-80h&L_j+40+80h .
\end{array}
```
Comparing the boxes excludes every nonadjacent pair. For residue 0 compare the second coordinate, for 1 with $h>0$ the first, for 2 the second, for 3 the first. At the join the later arm starts at height 5 and copies after its second start at heights at least 13. Its first horizontal coordinate is at least $L_j-11$. Thus at most the last two incoming and first two outgoing $W$ copies can interact across $C$. In an uninterrupted run of $W$ only copies within distance two can meet. The checks of $W^3$ and $W^3 C W^3$ suffice for every length.

There are no bad windows across a join other than the ones already inside $C$. For $9\le k\le12$ the latter start at $6-t,49-t$ for $0\le t\le k-9$. Thus for the first $m$ arms
$$ D=227m,\qquad (N_9,N_{10},N_{11},N_{12})=m(2,4,6,8). $$
A finite intercept requires $2L\ge227$. These finite arms may use more initial black sites as $m$ grows.

## Sufficiency

The four inequalities just obtained and $c_j\ge0$ define a polyhedron in five dimensions. Its recession cone is exactly the nonnegative orthant, because the inequality $b\ge322$ is included. Every point is a convex combination of vertices plus a nonnegative vector. One can also see this by moving inside the current face in both directions until another equality is reached, separating off a recession direction if an endpoint is infinite. The verifier takes every five-row subsystem of the eight inequalities, solves the independent systems over the rationals, and retains the feasible solutions. There are 14 distinct vertices.

Every word in [forbidden.txt](forbidden.txt) is verified by replay to have a conflict and physical proper end deletions. Only the conflicts are needed. The 253 words have total length 28,625. Take the 764 physical eleven-letter histories and add the proper prefixes of these obstructions of length at least twelve. Append one bit if the new twelve-block is physical and no forbidden word ends here. Before shortening, charge the four new windows. Move to the longest suffix in the state set. All shorter matching suffixes are suffixes of this one, so no partial match is lost. Every physical word of length at least eleven follows a path from its first eleven bits.

For each vertex let $w(v)=D(v)-\sum c_jN_j(v)$. Give each edge the gain from the new bit and subtract its four charges. Multiply by the common denominator of the vertex. Starting at eleven-bit histories with their complete scaled scores, propagate maximum labels. Finally test independently that all initial labels are large enough, every edge $x\to y$ of gain $g$ satisfies $p(y)\ge p(x)+g$, and every label is at most the scaled intercept. This proves the upper inequality on every finite path by telescoping. Shorter words have $D\le290$. All 19,738 states are reached and all 30,505 edges are checked for every vertex.

The search for forbidden words, which used failed high-scoring trials, is unnecessary for verification. No linear programming solver or floating-point comparison is used. Rebuild with Python 3.10 or newer in this folder.

~~~text
python -B verify.py
python -B verify.py 227/2 0 0 0
python -B verify.py 1 2 3 4
~~~

The first command proves the finite parts and should reproduce [check.txt](check.txt). The others query the formula, returning 645/2 and unbounded.

## All lengths

For the eight-legal obstruction see [MASS.md](../local/MASS.md). From 13 onward see [MIDDLE.md](MIDDLE.md), [TURNS.md](TURNS.md) and [LONG.md](LONG.md). The global and fixed-window relaxations coincide for every window length except 15. Neither proof assumes that the entire walk eventually follows a highway.
