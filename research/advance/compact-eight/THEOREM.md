# Why the three-by-three proof stops at eight letters

This note concerns a proof method. No infinite nonstandard orbit on a finite initial support is asserted. The finite test segments below can be made arbitrarily long. Their initial supports may grow with their length.

## Statement

Use the ant and the cyclic word $W$ from [check.py](check.py). Read white as 0 and turn right, read black as 1 and turn left, flip the site and advance one step. Start at the origin facing north. A finite word is eight-legal if each contained length-eight word occurs in $W^\infty$. For a finite black set $B$ put

$$
F(B)=\sum_{p\in\mathbb Z^2} f_{p_x+p_y\bmod 2}(m(B,p)),\qquad
m(B,p)=\sum_{i,j=0}^2 2^{3i+j}\mathbf1_{p+(i,j)\in B}.
$$

The two arbitrary real tables satisfy $f_0(0)=f_1(0)=0$. Their entries can have either sign. No rotation symmetry is assumed.

**Theorem 1.** Suppose $F$ has a uniform lower bound over all finite black sets. If $F$ is nonzero as a function of finite black sets, then some fixed eight-legal periodic word $u^\infty$ and some $c>0$ have the following property. For every $N\ge1$ there is a finite initial set producing $u^N$ with

$$ F(B_{N|u|})-F(B_0)=Nc. $$

The period $u$ is a rotation of one of thirteen words below. Each has a forbidden nine-letter cyclic factor. Consequently there is no nonzero $F$ in this class with a uniform upper bound on growth along all eight-legal finite segments. The conclusion still holds if corrections bounded independently of the board and segment length are allowed. This covers the additive patch rule in the [three-token certificate](../compact-nine/SPEC.md) with any fixed finite token context and fixed delays, since only a bounded number of squares can see a change between nearby cuts. A uniform bound on the possible gaps between cuts suffices.

**Theorem 2.** For an arbitrary fixed finite shape in place of the square, with the same freedom of two parity tables, even the single period $G=0111100001$ obstructs a uniform decrease proportional to the number of bad nine-letter windows, up to any bounded correction. The lower-bound assumption on $F$ is unnecessary for this second claim.

## A periodic strip and its finite copies

Let $u$ have length $L$, net turn zero and displacement $d=(d_x,d_y)\ne0$. Its coordinate sum is even. Number the sites visited within one copy by $p_j$ for $0\le j<L$. Every lattice point can be written uniquely as $r+kd$, using $k=\lfloor x/d_x\rfloor$ if $d_x\ne0$ and $k=\lfloor y/d_y\rfloor$ otherwise. Here $r$ represents a class modulo $\mathbb Z d$.

If $p_j=r+k_jd$, the bi-infinite repetition visits $r$ at time $j-k_j L$. Sort those times for each visited class. Alternation of the listed bits is necessary and sufficient for the bi-infinite repetition. At $r+kd$ the same visits occur $kL$ steps later. Write $A(r)$ for the first read and $C(r)$ for the complement of the last read. For each unvisited class choose a common value $A(r)=C(r)$. This gives a board $B$ at time zero by applying all flips before time zero to the first-read colours, separately at each site. Each site has only finitely many visits. At time $L$ the board is $B+d$. Far along a fixed class the colour tends to $A(r)$ at $+\infty$ and to $C(r)$ at $-\infty$.

Even when $B$ itself is infinite, the change in its local sum over one period is a finite sum, as only visited cells can change. On each anchor class the summands telescope under translation by $d$. The contribution of this class is the score on the outgoing mask from $C$ minus the score on the incoming mask from $A$. Only classes of anchors whose shape meets $A\mathbin\triangle C$ need consideration. Denote the resulting linear functional on the score tables by $\Delta$.

The change after $N$ periods is exactly $N\Delta$. To obtain a finite initial board, keep the initial values on all translates of the scoring shape that meet the $N$-period visit set, and on all visited sites themselves. Set every other site to white. The read sequence is unchanged, and every anchor whose score can change sees the same initial and final colours. This proves the exact identity for finite supports. Fixed additional letters before or after the test segment can also be retained by extending the visit set.

## Using all four headings

Each tested period visits all four headings. At an occurrence $j$ of heading $h$ in clockwise quarter turns, translate the origin to $p_j$ and rotate by $-h$. The transformed test starts at the required pose and reads a cyclic rotation of $u$. For a three-by-three square the corner adjustment under a quarter turn has even coordinate sum. The parity change from translating by $p_j$ equals $h\bmod 2$, since every step flips both heading parity and position parity. Write $\rho$ for the rotation of a mask taking offset $(i,j)$ to $(j,2-i)$. In the old coordinates the transformed test has tables
$$ f^{(h)}_a(m)= f_{a+h\bmod2}(\rho^{-h}m). $$
The incoming and outgoing profiles are independent of the finite phase shift. Averaging the four growth rates is therefore equivalent to testing
$$ \bar f_a(m)=\tfrac14\sum_{h=0}^3 f^{(h)}_a(m). $$
Now $\bar f_1(m)=\bar f_0(\rho m)$ and $\bar f_0(\rho^2 m)=\bar f_0(m)$.

A uniform lower bound for $F$ implies $F(B)\ge0$ for each finite $B$. Otherwise arbitrarily many widely separated even translates would violate that bound. The functional $\bar F$ for the averaged tables is the average of $F$ on the four rotated boards with the corresponding translations of parity $h$. Thus $\bar F\ge0$, and it is nonzero whenever $F$ is nonzero, since the identity transformation occurs in the average.

## Integer identity

For a finite nonempty subset $P$ of a three-by-three square let $E(P)=\bar F(P)$. Classify $P$ up to even translations and quarter turns accompanied by an odd translation. There are 218 classes. If all $E(P)$ vanish, then $\bar F$ vanishes on every finite set. Indeed define
$$ g(A)=\sum_{C\subseteq A}(-1)^{|A|-|C|}\bar F(C). $$
If a nonempty finite $A$ is contained in no three-by-three square, then in the contribution of every anchor one site of $A$ lies outside that square. Toggling its membership in $C$ cancels that contribution. All sums can be restricted to finitely many anchors meeting $A$. For $A$ inside a square, $g(A)=0$ follows from the assumed vanishing. Finally $\bar F(B)=\sum_{A\subseteq B}g(A)$ by inclusion-exclusion.

The file [strips.txt](strips.txt) has 205 rows. In a row the first field names a period, the second is a hexadecimal integer setting unvisited classes and the third is a positive integer coefficient $w_i$. For an anchor represented by $(x,y)$, inspect the nine sites $(x+i,y+j)$. Take the union of these class lists for all anchors meeting a changed class, remove visited classes, and sort the remaining representative pairs lexicographically. Bit 0 of the hexadecimal field is the value of the first pair. The other unvisited classes may all be white.

The following exact identity is checked by [check.py](check.py) in the 271 independent nonwhite half-turn mask columns.
```math
 \sum_{i=1}^{205} w_i\,\Delta_i(\bar f)=\sum_{P} c_P\,E(P),
 \qquad 1\le c_P\le7562.
```
The left coefficients sum to 263961. All 218 right coefficients are positive and sum to 15041. For clarity, the helper function that obtains candidate right coefficients can be replaced entirely. The final check recomputes the full sum for each finite pattern, including all squares meeting its boundary, and verifies the identity coefficient by coefficient. A convenient way to derive the helper is to take the full square, subtract the average pairs obtained by deleting a row or a column at either end, then add the average of the four corner two-by-two squares. For a fixed subpattern of width $a$ and height $b$, the net number of windows containing it is $[(4-a)-(3-a)][(4-b)-(3-b)]=1$. Only the final checked identity is used.

Since $\bar F$ is nonnegative and nonzero, at least one right-hand term is positive. Some strip therefore has strictly positive averaged growth. At least one of its four normalized phases has strictly positive growth for $F$, proving Theorem 1. Signed tables can define an identically zero total by cancellation, so the conclusion concerns the total functional.

## The single-period obstruction for any finite shape

For $G$ the displacement is $(1,1)$. Label classes by $t=y-x$. Incoming colours on $t=-2,-1,0,1$ are $0,1,1,1$, outgoing colours $1,1,1,0$. At unvisited classes choose colours so the incoming profile $a(t)$ is black at negative odd $t$, at $0$ and $1$, and at even $t\ge2$. The entire outgoing profile is then $a(t+2)$.

For any fixed finite scoring shape let $q(t)$ be its incoming score at anchor $(0,t)$. Translating the anchor by two lines preserves its parity. The total change per period is $\sum_t(q(t+2)-q(t))$. It equals the sum over two consecutive anchor parities on the right checkerboard tail minus that on the left checkerboard tail. Start instead one step later at $(1,0)$ and rotate the coordinates to face north. The two tails are still checkerboards and their colours relative to absolute parity have both been complemented. Along the new diagonal, a transverse shift of two lines again preserves parity. Consequently the two checkerboard sums exchange roles and the two growth rates are opposite. One is nonnegative. The cyclic word has exactly one bad nine-letter position per period, starting at offset 3. The finite realizations above have an unbounded number of these defects. This proves Theorem 2.

## Reproduction and scope

Run from the repository root with Python 3.10 or later, without optimization flags.

~~~sh
python -B advance/compact-eight/check.py
~~~

The period names use first returns to the marker 100001. Enumerate all seven-bit cyclic histories of $W$ ending with this marker. Extend by a single bit, require the new eight-bit suffix to be legal and the word to replay physically, and stop at the next marker. The 19 distinct appended strings, sorted by length and then lexicographically, receive labels A through S. This is a compact way to store the words. The verifier also checks each full cyclic word directly.

|Period|Length|Displacement|Bad cyclic nine-letter positions|
|---|---:|---|---:|
|G|10|(1,1)|1|
|H|10|(1,−1)|1|
|K|14|(−3,−1)|1|
|P|22|(1,3)|1|
|JQ|36|(4,4)|4|
|DEGG|36|(4,2)|3|
|DEHG|36|(4,0)|3|
|DEHH|36|(4,−2)|3|
|CGGG|38|(5,3)|3|
|CHGG|38|(5,1)|1|
|CHHG|38|(5,−1)|1|
|JKQ|50|(7,5)|5|
|JQP|58|(5,7)|5|

The search used floating-point linear programming. The verifier needs only the displayed definitions and the integer rows. The theorem leaves open larger local scores with neutral cycles, spatial weights, nonlocal information and arguments using global extendibility on finite support.

