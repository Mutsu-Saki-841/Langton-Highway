# Six independent seed statistics at a single profile

Fix a starting site and heading. On a reading from a finite black seed,
let $A_0$ be the set of visited sites that were black on their first
visit. Removing any unvisited black sites preserves the reading.
Conversely every site in $A_0$ is required by that reading. Thus $A_0$
is its unique minimal seed.

For entry $E=n$ consider the six integers
```math
                  (m,v,x_-,x_+,y_-,y_+),                              \tag{1}
```
where $m=|A_0|$, $v$ is the number of distinct sites read at times
$0,\ldots,n-1$, and the other four entries are the signed coordinate
extrema of $A_0$ in that order. We will only use nonempty $A_0$.
Let $d$ count the finite standard lengths at least 149, as in
[NINE §1](NINE.md). Let $\lambda>1$ satisfy
$\lambda^{-18}+\lambda^{-28}=1$.

**Theorem.** Fix integers $b\ge1$ and $0\le d\le b$. For every
$\epsilon>0$ and every sufficiently large integer $n$ there is **one**
complete profile at $N_9=b$, $E=n$, in the indicated stratum, with
at least $c_{\epsilon,b} n^6$ different six-tuples (1).
Each of these tuples occurs for at least
```math
                         \exp((\log\lambda-\epsilon)n)                 \tag{2}
```
different minimal finite seeds. All the chosen readings can share the
same multiset of length-149 words starting before $n$, and the same
entire tail from $n$.

The polynomial order is best possible. The first $n$ letters touch
only $n$ sites, all within radius $n$, and the standard ray has only
boundedly many black first reads within its own path. They occur within
a bounded displacement from the entry point by the period check of
[NINE §6](NINE.md), also after aligning a phase. Thus each coordinate
has $O(n+1)$ choices. The exponential rate in (2) approaches the upper
bound of [GROWTH](GROWTH.md) as closely as desired.
For the sharp count of resource combinations with a prescribed
minimum number of realizations, see [FIBERS](FIBERS.md).

For example, the same single profile gives order $n^3$ different triples
of minimal black count, distinct sites before entry and minimal
maximum-norm radius. Indeed the largest absolute coordinate in (1)
is that radius, and fixing it leaves only $O(n^3)$ choices of the four
extrema. There are also order $n^2$ different pairs $(m,v)$.

## 1. Two different savings from contact

We use the actual binary words of [NINE](NINE.md), with $B$ the
18-bit token. First consider isolated northbound arms of $B,C$.
Once a predecessor in that arm is present, every $B$ requires two
black first visits among ten fresh sites, while every $C$ requires
five among fourteen. This follows by replaying the four adjacent
pairs. Nonneighbors are disjoint by their heights.
If a second arm visits sites of the first one, the required black
count can be smaller than the sum of these individual counts.

The following two contact rules have different savings. They are
given in true starting coordinates.

1. On an old northbound $B$ line, put one token at $(0,0)$.
   A later **southbound** line with true origins $(j,3j)$ can meet
   that token only for $j=0,1$. At $j=0$ the shared site is $(0,0)$
   with old post-color and new first color both 0. At $j=1$ the
   shared sites are $(0,1)$ and $(1,2)$, with matching colors 0 and 1.
   The other tokens of the same line do not share these sites.
   The saving per old token away from ends is therefore one black
   first visit and three fresh sites.
2. On an old northbound $C$ line put one token at $(0,0)$.
   A second **northbound** line with origins $(3,4j-1)$ meets it
   only at $j=1$. The shared sites are $(2,2)$ and $(2,3)$ with
   matching colors 1 and 1. Each belongs to just one copy on each
   arm. The saving is two black first visits and two fresh sites.

All claims about post-colors take the color after the flip. The
heights in [NINE §6](NINE.md) restrict the tests to finitely many
offsets. In particular $B$ has read heights $0$ to 2, and $C$ has
heights $-1$ to 3. These rules are checked in [box.py](box.py).

## 2. A program with six parameters

Take $g=128$ and $N$ a large integer. Choose
```math
        N/4\le f,q\le N/3,\qquad
                 N/100\le a,h,k,t\le N/50                           \tag{3}
```
independently as integers. Put $U=8N+k$, $G=BBBCAB$. Define the
following token word, where $V$ is any complete word on $B,C$.
```math
\begin{aligned}
 Z={}& C^g B^f AA B^N C^{g+a} B^{9N-f-2t}\\
    & C^N G\
      C^{U-g}B^t C^g G\
      C^{13N+h}G\
      C^{U-g}B^{t+1}C^g G\\
    & C^{12N+h+q} B^g C^{2N-q+g-2k-2h-a}\ V C^{16}.
\end{aligned} \tag{4}
```
The two $A$ letters in the first line form the fold giving the
first contact. The four $G$ bends in the second line enclose that
fold in a larger rectangle. The last line passes alongside its first
northbound side, producing the second contact.

If $d=b$, prepend $W^{16}J$. Otherwise prepend nothing. In both cases
append
```math
     S(T')^{16}I\,(WP)^{b-1-u}(W^{16}P)^u W^\infty,
                    \qquad u=\min(d,b-1).                           \tag{5}
```
All literals are as in [NINE §6](NINE.md). As there, remove $s=0$ or 1
leading bits to adjust parity. Before this deletion the heading at
the first $C^g$ is north. If there is an initial $W^{16}J$ it starts
facing east. Rigid motion restores the prescribed pose after deletion.

The first permanent letter is at the displayed final $W^\infty$ for
$b=1$, or seven letters earlier for $b>1$. The resulting entry is
```math
 \begin{split}
 n={}&1412N+1362+102g+|V|_{\rm bits}-s\\
    &\quad +1725\,1_{d=b}+118(b-1)+1560u-7\,1_{b>1}.
 \end{split} \tag{6}
```
In particular none of (3) occurs on the right. The total token counts
in (4), excluding $V$ and the four $G$ words, are
$10N+g+1$ copies of $B$, $44N+3g+16$ copies of $C$, and two $A$.
Each $G$ has 115 bits.

## 3. Geometry and physicality

### 3.1 The fold

Use the initial $C^g$ frame, with the origin at its start. The true
motion of $AA$ in its own frame is $(-1,-3)$ followed by a half turn.
The $B^f$ starts at $(0,4g)$. The reversed $B^N$ therefore starts at
$(f-1,4g+3(f-1))$ and passes precisely along the first contact line
of §1. Its last endpoint has coordinates
$(f-1-N,4g+3(f-1-N))$. The interior contacts are exactly those
listed there. At the ends use the local replay
```math
                     C^g B^{2g} AA B^{4g} C^g .
```
It covers the fold and the passage by the old $C^g,B$ joint.
Indeed any shared site between the reversed line and the initial
$C^g$ is close to horizontal coordinate 0 and hence within a bounded
number of $B$ copies of that joint. The optional $W^{16}J$ is within
64 of the origin and at horizontal coordinates from $-40$ to 8.
By the time the returning line gets down to those heights, its
horizontal coordinate is less than $-100$. The initial standard seam
itself is the checked one in [NINE](NINE.md). After the returning
line the further $C^{g+a},B^{9N-f-2t}$ move away from the fold.

### 3.2 The large rectangle

Take as new origin the beginning of the first $C^N$ on line two of
(4), turning the axes by a half turn to make that side northbound.
The coordinates of this origin in the earlier frame are
```math
                      X=2f-10N-1+2t,\qquad Y=3X-4a.                 \tag{7}
```
In the new frame the preceding folded part, with the approach to
this origin, lies in
```math
                      [-12N,4]\times[-36N,4]                         \tag{8}
```
for large $N$. This follows from the positions in §3.1 and the
monotonicity of the last two straight runs. Apart from the final
approach by $B$, its horizontal coordinate is less than $-7N$.

In the new coordinates the four true positions just after the
successive $G$ words are
```math
\begin{array}{c|rr|c}
      &x&y&\text{heading}\\\hline
   1& -2& 4N+13 &\text{west}\\
   2& -4U-3t-15&4N+t+11&\text{south}\\
   3& -4U-3t-13&-48N+t-4h-2&\text{east}\\
   4& 3&-48N-4h-1&\text{north}.
\end{array}
```
Indeed $G$ moves by $(-2,13)$ and turns left. The west, south and
east sides respectively lie above, to the left of, and below (8)
by linear margins. These three sides have only the incident contacts
at their ends with one another and the first northbound side, covered
by the $C^g G C^g$ check. As in [GROWTH §5.2](GROWTH.md), in each
corner frame the incoming height is nondecreasing and the outgoing
arm goes west with nondecreasing height. Only the last and first
buffers can interact at a corner. The fourth corner lies below the
start of the first side by a linear margin.

The next $C^{12N+h+q}$ goes north at $x=3$ from height
$-48N-4h-1$ to $4q-1$. The only old region it can touch beyond its
incident corner is the first $C^N$ and the last few incoming $B$
blocks there. The old incoming $B$ blocks have origins $(-j,-3j)$,
so only bounded $j$ can matter. The interior overlap is exactly the
second rule of §1, for $q+O(1)$ old tokens. To cover both contact
endpoints we replay $B^g C^{4g}$ from $(-g,-3g)$ north, and on
the same board $C^{2g} B^g C^g$ from $(3,-4g-1)$ north. At the
outgoing $B$ turn the $B$ read sites have horizontal coordinates
at least 3, beyond the old $C$ sites. This also explains why no
additional contacts arise as the overlap is lengthened.

After this $B^g$, the remaining long $C$ run ends at
```math
                   (3+g,\ 8N+7g-8k-8h-4a-1).
```
It is well to the right of the old northbound line, and ends above
all earlier turns by a linear margin. Every choice of $V$ can now
be used. The suffix in (5) has only the contacts of
[NINE §§6–7](NINE.md). The infinite tail has only finitely many
black first reads. This proves physicality on finite support.

### 3.3 Costs and standard lengths

The fold has no bad nine-start, as the direct fold test verifies.
The straight interiors, bends and terminal joints have exactly the
costs in [NINE §§6–7](NINE.md). In particular $N_9=b$, with one
defect at the joint through $S$ and one at each displayed $P$.
There is no long standard interval in the straight runs or at the
fold and bends, by the local replay or the token table of
[NINE §2](NINE.md). The prefix when present and the $u$ long
standard runs in the suffix yield precisely $d$ finite long lengths.
The short $WP$ runs give none. This proves (6).

## 4. Recovering the six parameters up to bounded choices

For now fix the length, the $B,C$ counts and the end neighborhoods
of $V$. Let $B_0,C_0$ be the corresponding total $B,C$ counts of
(4). Let $V_x,V_y$ denote the displacement of $V$ in the northbound
frame, so $`V_x=\#B(V)`$ and $`V_y=3\#B(V)+4\#C(V)`$.

Isolating the straight runs would give $2B_0+5C_0$ black first
visits and $10B_0+14C_0$ distinct sites up to bounded errors.
There are only a bounded number of nonstraight pieces. By §§1 and 3
the only unbounded corrections are the two contacts, so
```math
 \begin{split}
             m &= 2B_0+5C_0-f-2q+O_b(1),\\
             v &= 10B_0+14C_0-3f-2q+O_b(1).
 \end{split} \tag{9}
```
The end deletion, the finite exterior and the black first reads of
the permanent tail affect only the error. The two coefficients have
determinant $-4$. Thus $m,v$ fix $f,q$ up to boundedly many choices.

In the original first $C^g$ frame the extrema of the necessary
initial black sites satisfy
```math
 \begin{split}
        x_- &= X-3-g-V_x+O_b(1),\\
        x_+ &= X+4U+3t+O_b(1),\\
        y_+ &= Y+48N+4h+O_b(1),\\
        y_- &= Y-8N-7g+8k+8h+4a-V_y+O_b(1).
 \end{split} \tag{10}
```
The signs here use the half turn between frames. Indeed the local
horizontal maximum is reached at the far end of $V$, the minimum on
the long south side, the vertical minimum at the end of the east
side, and the vertical maximum above the exit. The constant buffers
and the terminal joint affect these bounds by bounded amounts. In
each case an isolated straight token within bounded distance of the
extremum has a black first read. For instance one can use the $C$
buffer following $V$, the interior of the south side, and the final
$C^g$ buffer before the fourth bend. The only unbounded future motion
is in the standard tail, which has no late black first reads. Hence
the coordinate bounds also hold for the **minimal seed**.

With $f,q$ fixed up to bounded choices, $x_-$ determines $X$ and
then $t$ by (7). Next $x_+$ determines $k$. Substituting (7) in
$y_-$ eliminates $a$ and determines $h$. Finally $y_+$ determines
$a$. All determinations have bounded integer ambiguity independent of
$n,N,V$. A fixed translation and rotation by a multiple of $90^\circ$
restore the prescribed frame for each choice of the fixed external
pieces. This just permutes the signed bounds and adds known constants.
Thus no six-tuple (1) accounts for more than a bounded number of
parameter lists (3) when the stated $V$ data are fixed.

## 5. One common profile and exponentially many realizations

Choose $N=\lfloor\delta n\rfloor$ with fixed $\delta>0$ sufficiently
small in terms of $\epsilon$. Use $s=0$ or 1 in (6) to give $V$ an
even target bit length $L$. Then $L=n-1412N+O_b(1)$ is large and
positive. By [DYNAMICS §2](DYNAMICS.md) there are $\gg\lambda^L$
different $V$ words of this length. Group them by

* counts of $B,C$,
* the first and last 149 bits,
* the multiset of all length-149 windows fully contained in $V$.

There are at most $(L+1)^{C}$ groups for an absolute constant $C$,
since all the pattern sizes here are fixed. Retain a largest group.
For small enough $\delta$ its size exceeds
$\exp((\log\lambda-\epsilon/2)n)$ eventually.

Vary all six parameters in (3) and $V$ in this group. Every variable
power outside $V$ is longer than 149 bits for sufficiently large $N$.
Each length-149 window sees a fixed seam neighborhood, a uniform
periodic interior, or the chosen group data of $V$. Specifically,
in a run of copies of one token, adding a copy increases the number
of internal windows of each type by the corresponding cyclic count.
All seam neighborhoods are unaffected. The total numbers of $B,C$
copies outside $V$ are fixed by (6). Thus even the entire multiset of
149-windows starting before entry is fixed. This gives all short
histogram data. The longer scores and the permanent phase come from
the fixed exterior by §3.3. Consequently the complete profile is common.

The readings are distinct. Undo the fixed initial deletion, remove
the fixed exterior and parse (4) by the prefix-free code of $A,B,C$.
The first repeated powers determine $f,a,t$. The west and south
sides determine $k,h$, and the length before the final $B^g$ drift
determines $q$. The residual $V$ is then known. Each different
reading requires a different minimal seed by determinism.

For each of the $\gg_{\epsilon} n^6$ parameter lists, (9)–(10)
allow only $O_b(1)$ different integer tuples as $V$ varies in the
chosen group. Some tuple for that list therefore has at least (2)
realizations for large $n$. Conversely each such tuple can come
from only $O_b(1)$ lists by the inversion in §4. This proves the
theorem.

## Checks

Run `python -B box.py`. The script replays the two local contact
rules and both ends of each contact, the bends, and a family of
finite examples. The unbounded estimates use the explicit formulas
and separation arguments above.

