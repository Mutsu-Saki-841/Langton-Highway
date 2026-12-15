# An eight-legal sweep through a square

Use the ordinary square-grid ant. Start at $(0,0)$ heading north.
Read white as 0 and turn right, read black as 1 and turn left, flip
the site and advance one step. Let $W$ be the word of length 104 in
[construct.py](construct.py). Count a bad start for length $r$ when
the next $r$ bits do not occur in the cyclic word $W$. Their total
is $N_r$, and $E$ is the earliest time after which the reading always
follows one phase of $W$. The radius of the seed is its largest
maximum norm.

## 1. Results

**Theorem 2.** For every integer $t\ge2$ a finite seed gives
```math
\begin{aligned}
 m&=92t+13,& R&=12t+71,\\
 N_8&=0,&N_9&=38t-21,\\
 N_{14}&=300t-147,&N_{21}&=460t-158,\\
 E&=2496t^2+9072t+4461.
\end{aligned}
```
All reads before $E$ lie in $Q_{R+1}=[-R-1,R+1]^2\cap\mathbb Z^2$.
The least $r$ with $N_r=E$ is $1248t+3687$. In particular $N_5=0$.
The mass is the smallest possible for this **specific** read word.

**Theorem 3.** Fix any $\lambda>0$, let $L$ be a sufficiently large
integer and put $r=\lfloor\lambda L\rfloor$. There are seeds in
$Q_L$ with $N_8=0$, $m+N_{21}=O_\lambda(L)$ and
```math
 N_r=E=\frac{52}{3}L^2+O_\lambda(L).
```
Every bad start here is at a read inside $Q_L$. The coefficient
matches the [local upper bound](PACKING.md) for all families with
$N_{21}=O(L)$. No upper bound on starts outside the square is assumed.

More generally, for $r\to\infty$ the same construction gives
$m+N_{21}=O(L+L^2/r)$ and
$N_r=E=(52/3)L^2+O(L+L^2/r)$. For the linear regime the proof gives
explicit upper coefficients
```math
\begin{array}{c|c}
\text{quantity divided by }L &\text{upper limit at most}\\\hline
m&23/3+312/\lambda\\
N_9&19/6+208/(3\lambda)\\
N_{14}&25+988/(3\lambda)\\
N_{21}&115/3+572/\lambda
\end{array}
```
When $\lambda\ge104$ the terms involving $1/\lambda$ can be omitted.
The construction allows zero budget through length eight. No
positive budget at length nine or above is claimed to be minimal.

## 2. Four turns and a straight joint

Use coordinates $d=x+y$, $f=y-x$ and headings $0,1,2,3$ for
north, east, south, west. A clockwise quarter turn sends
$(d,f)$ to $(f,-d)$. A copy of $W$ from heading zero adds $(0,4)$
and restores the heading. Its eleven lines have $-7\le d\le3$.
See [the single-period table](PACKING.md#1-the-interior-of-a-power-of-w).

For a joint $U$ specify two indices $p,q$ and a core $c$, and use
the word
```math
 U=W[0:p]\ c\ W[q:104],
```
with zero-based half-open indices. These are the exact cores.

~~~text
A  14  25  1011000011010000100100001111010000100001111010000101100001101000010000111101000010111100001011110000101101100001101000010
B  62   0  1000010010000100100001001000010010000101100001100001
K  14  16  1
J  14  16  10110000110100001 (00100001)^j
Y  14 103  101100111100110000110
~~~

The initial pose of a joint in the table is $(0,0,0)$.
In the $J$ row use $j\ge6$ and write $J_j$.
The mass column is the number of new black sites to arrange at
the turn, with the incoming road already running.

|joint|length|mass|final $(d,f,h)$|range of $d$|range of $f$|largest outgoing coordinate|
|---|---:|---:|---|---|---|---:|
|$A$|214|25|$(8,2,2)$|$[-3,15]$|$[-4,14]$|6|
|$B$|218|15|$(-16,14,2)$|$[-19,3]$|$[0,20]$|14|
|$K$|103|15|$(3,7,1)$|$[-3,9]$|$[0,14]$|6|
|$J_j$|$119+8j$|$18+j$|$(5+2j,9+2j,1)$|$[-3,2j+11]$|$[0,2j+16]$|6|
|$Y$|36|18|$(0,8,0)$|$[-6,3]$|$[0,14]$|6|

The ranges include the sites read by the joint and the marks prescribed
by its stencil. The last column measures the largest longitudinal
coordinate after shifting the origin to the final pose and rotating
that heading to north. For $J_j$ and $K$ we also have
$0\le f-d\le10$, and the mark set for $K$ attains ten.

**How to determine the stencils.** On any proposed finite path, successive
reads at one site must alternate. If they do, putting black precisely
at the sites first read as black realizes that path, since other sites
are never queried or start white. Denote the first-black set for $W$
by $I$. It has 13 elements and is the same for $W^\infty$ by the
single-period table, since all new sites after the first few periods
require white. The finite verification checks $W^5$.

Replay $W^3 U W^5$ from $(0,-12,0)$. Use its first-black set minus
$I$ translated to that starting position as the stencil $S_U$.
All the subtracted sites are indeed required. The local replay also
works with arbitrary extra standard periods on the incoming and
outgoing ends. This follows by the separation of Section 3, or by
the range bounds together with the single-period table.

**Why the variable row is finite to verify.** Put $X=00100001$ and
split this local replay into
```math
 P=W^3 W[0:14]\,10110000110100001,\qquad X^j,\qquad Q=W[16:104]W^5.
```
$P$ ends at $(3,7,3)$, and each $X$ adds $(2,2)$ without changing
the heading. Their $d$ ranges, including the two road ends, are
```math
 P:\ [-7,5],\qquad X_i:\ [3,7]+2i\ (0\le i<j),\qquad
 Q:\ [1,31]+2j.
```
Thus $X_i$ for $i\ge2$ can meet only the preceding two copies among
earlier pieces. $Q$ for $j\ge3$ can meet only the previous three
copies. These relative visits are fixed translations. Checking $j=3$
and $4$ therefore proves alternation for every larger $j$ and proves
that the mass increases by one per added copy. The ranges of the
translated pieces also give the bounds in the table. Every mark of
$J_j$ is visited in the joint itself, as is also true for $A,B,K$.
For $Y$, twelve marks are in the beginning of the following road.

## 3. Joining local replays

Write the recipe as successive pairs $(n,U)$, each meaning $W^nU$,
with $W^\infty$ at the end. All the full-road gaps of this construction
have $n\ge8$. The initial seed is
```math
 I\ \cup\ \bigcup_U \text{the image of }S_U
           \text{ in the position and heading at the start of }U.       \tag{1}
```
The union is over occurrences. The maps are specified by the final
poses in the table and the stated rotation rule.

Here is the local check used each time two consecutive joints share a
road, after excluding contacts with unrelated roads. Cut that road
three periods before the next joint. At this cut its previous joint is
at least five periods behind, so its last outgoing coordinate relative
to the cut is at most $14-20=-6$. The next joint is at least
$12-4=8$ ahead. The actual power of $W$ before the cut reaches at
most six units ahead. The part beginning at the cut never goes behind
the cut before that next joint. Hence any contact across the cut
is an ordinary contact of $W$ with itself, with longitudinal
coordinate between zero and six.

The read histories at such a contact coincide with the ordinary
infinite road. The final colours of the left part on those sites give
exactly the required first reads of the right part, including any
marks in the translated copy of $I$ used for its local test. This
follows by replaying the overlapping periods, as in the proof for
$W^\infty$. Each such mark is in the real overlap with the left
road because the interior starts white. Thus an artificial copy of $I$
at an internal cut is unnecessary. There is no other contact to
change the local first-read rule. Only the very first $I$ remains
in (1). The last road continues indefinitely by the same argument.
The range bounds apply to marks as well as reads, so these cuts
also give disjoint stencils.

In the next two sections we verify the separation needed for this
argument. More explicitly, at a site shared by pieces of the path,
those pieces all lie on one road with its two adjacent turns, or
in the neighbourhood of a single turn with its incoming and outgoing
roads. Multiple visits inside one turn are part of its own replay.
The extra straight joints introduced in Section 7 occur along a
single road and satisfy the same cut test.

## 4. Recipe and positions

Set $H=24t+48$ and $j=12t-18$. Append the following pairs in order.

1. For $i=0,\ldots,t-1$ put $D=24i$. Append
   $((H-D)/2,A)$, using $H/4$ in place of $(H-D)/2$ for $i=0$.
   If $i<t-1$ append $((H-D-18)/2,B)$. For $i=t-1$ append
   $(54,J_j)$ instead.
2. Append $(8,K)$.
3. For $i=1,\ldots,t$ put $D=24i$. Append
   $((H-D)/2,B)$, adding 22 to the repetition count for $i=1$.
   Then append $((H-D-6)/2,A)$.

End with $W^\infty$. The first part sweeps the positive $d$ half of
the square. The long joint $J_j$ and the short turn $K$ take the ant
along the outer edge and point it up the first negative lane.
The last part sweeps the negative half and then escapes.

For clarity the positions of all joints are listed below, immediately
before reading their first letters.

|occurrence|$d$|$f$|heading|
|---|---:|---:|---:|
|positive $A$|$D$|$H-D$|0|
|positive $B$|$D+8$|$-H+D+38$|2|
|$J_j$|$D_0=24t-16$|$D_0-H-78$|2|
|$K$|$-17$|$-H-67$|3|
|negative $B$|$-D$|$H-D$|0|
|negative $A$|$-D-16$|$-H+D+26$|2|

The $J_j$ endpoint is $(15,-H-67,3)$. The $K$ endpoint is
$(-24,-H-64,0)$. The final infinite road starts at
$(-24t-24,-24,0)$. All these identities follow by adding the
rotated displacements in Section 2. The number of full periods in
the pairs, excluding periods inside joint words, is
```math
 P=24t^2+78t+45.
```

## 5. Separation, radius and mass

A road heading north at $d=a$ uses $[a-7,a+3]$ and one heading south
uses $[a-3,a+7]$. In the positive part the starts of the two types
are $D,D+8$. In the negative part they are $-D,-D-16$, with one
last outgoing north road at $-24t-24$. Consecutive lanes in either
half are disjoint and have exactly one unused transverse line between
them. The two groups are disjoint too. Each $A$ or $B$ lies in the
span of its two incident lanes, including the one intervening line.
Thus a site on a lane can meet only the road on it and its two
adjacent turns. The line between lanes can meet only the associated
turn. The cuts of Section 3 apply independently on each lane.

It remains to check the connection $J_j,W^8,K$.

* In the positive part, excluding the last southbound road to
  $J_j$, all reads and marks satisfy $d-f\le H+19$. For a northbound
  road $f\ge-H+D$, $d\le D+3$. For an $A$ use $d\le D+15$ and
  $f\ge H-D-4$. For a regular southbound road $f\ge-H+D+32$ and
  $d\le D+15$. For a $B$ use $f\ge-H+D+18$ and $d\le D+27$.
* At $J_j$, $9\le d\le D_0+3$ and $H+78\le d-f\le H+88$.
  The eight intervening periods satisfy
  $-23\le d\le15$, $-H-74\le f\le-H-64$. At $K$ we have
  $-31\le d\le-17$ and $-H-70\le f\le-H-58$.
  These three parts all have $d-f\ge H+27$, so none touches the
  earlier positive part. The last southbound road has
  $d\ge D_0-3\ge29$, so only $J_j$ can meet it.
* $J_j$ is disjoint from every negative lane. $K$ and the intervening
  periods can meet only the first negative lane or its initial turn
  neighbourhood. In that lane the coordinate $f$ starts at $-H-64$
  and increases, so there is no contact with the distant $B$ end.
  The only possible common $f$ of the intervening periods and that
  rising road is $-H-64$, at the beginning of the latter.
  At $d\le-21$ the intervening periods are already among the last
  three before $K$. Such contacts are therefore included in the
  local replay of $K$.

This proves the needed separation. For an additional $Y$ on any
road, the transverse range stays on the same lane, and over the two
periods it replaces its $f$ range is contained in their range. Its
marks satisfy the same bounds. Thus this argument also covers
Section 7.

For the radius, twice the maximum norm is $|d|+|f|$.
The two ordinary halves outside the connection and its two incident
roads satisfy $|d|+|f|\le H+40$, by the same position table.
The last road into $J_j$ has $|d|+|f|\le H+91$ and the first road
after $K$ has $|d|+|f|\le H+95$. The $J_j$ bound is $H+88$.
The intervening periods give $H+97$, which rounds down to $H+96$
by parity. They have no independent marks. At $K$ the expression is
$H+84+f_{\rm local}-d_{\rm local}\le H+94$, with equality for a
mark of $K$. No new marks are required on the final infinite road.
The first negative road after $K$ can have additional $Y$ marks.
Even there the bound $H+95$ rounds down to $H+94$. Hence the
exact initial radius and the bound on pre-entry reads are
$(H+94)/2=12t+71$ and $(H+96)/2=12t+72$ respectively.

There are $2t$ occurrences of $A$, $2t-1$ of $B$, one $K$ and one
$J_j$. By (1) the number of black sites is
```math
 13+25(2t)+15(2t-1)+15+(18+j)=92t+13.
```
Every marked site is needed on its own first global read. This
proves the mass assertion for the displayed word.

## 6. Window counts and exact saturation

Use a local word $WUW$. Count the length $k$ bad starts in that
word, which for $k\le45$ can arise only from windows meeting the
displayed core. The neighbouring cores in the recipe are much
farther apart. The following counts thus add exactly.

|joint|$k=8$|9|14|21|
|---|---:|---:|---:|---:|
|$A$|0|7|59|110|
|$B$|0|6|49|72|
|$K$|0|1|8|21|
|$J_j$|0|$2+j$|$20+7j$|$37+8j$|
|$Y$|0|4|19|33|

Moreover **every** length-45 window meeting the core is bad. For
the variable joint, $X^j$ already has length at least 48. A window
of at most 45 letters can meet at most one of its two external
boundaries. Adding one $X$ therefore adds the cyclic counts of
$X$ itself. These are $0,1,7,8,8$ at lengths $8,9,14,21,45$.
The check at $j=6$ and the cyclic counts prove the table for all
$j\ge6$.

A longer window meeting a core contains a length-45 window
meeting it. Every window missing the cores is standard. Consequently
for $r\ge45$, if $b_i$ are the lengths of the standard gaps before
the first core and between consecutive cores, we have
```math
 N_r=E-\sum_i(b_i+1-r)_+,\qquad (x)_+=\max(x,0).                 \tag{2}
```
Indeed $E$ is immediately after the last core, since the last
core letter is itself a bad length-45 start. If the pairs are
$(n_i,U_i)$ then
```math
 b_1=104n_1+p_1,\qquad
 b_i=104-q_{i-1}+104n_i+p_i\quad(i>1).
```
The longest gap follows $K$ and precedes the first negative $B$.
It has length $104(12t+34)+150=1248t+3686$. This also exceeds
the gap $104\cdot54+93$ before $J_j$ for all $t\ge2$.
Together with monotonicity of $N_r$ this proves the sharp window
threshold. The last joint is $A$ with 79 ordinary letters after
its core. Hence
```math
 E=104P+214(2t)+218(2t-1)+103+119+8j-79
   =2496t^2+9072t+4461 .
```
Summing the table proves the remaining formulas of Theorem 2.

## 7. Any positive linear window length

The straight joint $Y$ has the displacement and heading of $W^2$,
and is shorter by 172 letters. In any pair $(n,U)$, while
$n\ge g+10$ emit $(g,Y)$ and subtract $g+2$ from $n$. Then emit
the remaining pair. Here $g\ge8$ is an integer. All road gaps now
have between eight and $g+9$ full periods and every original turn
is in precisely its old position. In particular the eight-period
bridge stays intact since its length is below $g+10$.
The separation and radius checks
apply unchanged. With $s$ inserted straight joints,
```math
\begin{aligned}
s&\le P/(g+2),& m&=92t+13+18s,\\
N_8&=0,& N_9&=38t-21+4s,\\
N_{14}&=300t-147+19s,& N_{21}&=460t-158+33s,\\
E&=2496t^2+9072t+4461-172s.
\end{aligned}
```
Equation (2) still applies. A standard gap has at most 150 letters
outside the full periods, by the possible adjacent pairs listed
above, including those with $Y$. Hence $r\ge104(g+9)+151$ suffices
for $N_r=E$.

Now set $t=\lfloor(L-72)/12\rfloor$ and
$g=\lfloor(r-151)/104\rfloor-9$. For sufficiently large $L$ and
$r$ these are admissible, and all pre-entry reads are in $Q_L$.
Since $P=L^2/6+O(L)$, the indicated estimates follow. In the
linear case $s/L\le52/(3\lambda)+o(1)$, giving the explicit
coefficients in Section 1. For $\lambda\ge104$ the original
construction already suffices since $1248t+3687\le104L-3801\le r$.

## 8. Reproduction

From the directory containing this file, run with Python 3.10 or later.

~~~sh
python -B check.py
python -B construct.py 2 --replay
python -B construct.py 2 --spacing 8 --replay --sites
~~~

[The verifier](check.py) replays the joints in Cartesian coordinates
and checks all the local tables. It also compares sample whole paths
against the [seed generator](construct.py). The finite local
computations and the disjointness and repetition arguments above
are what prove the unbounded family. The [recorded output](check.txt)
includes the sample paths. The generator takes time linear in the
number of joints plus the length of $J_j$ without `--replay` or
site sorting. The optional whole-prefix replay takes quadratic
time in $t$.

