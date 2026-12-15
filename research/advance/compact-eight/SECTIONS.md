# Recovering the ant from the board and bounding the number of changed sites

The argument is for ordinary two-colour Langton motion on the square lattice. It needs neither factor legality nor eventual periodicity. Sections 1–3 allow an arbitrary initial colouring, even an infinite one. All differences are taken over **finite** time intervals.

**Context.** See Atharva Jillhewar, [*Finite-Support Periodic Highways of Langton's Ant*](https://atharva12456.github.io/langtons-ant-highway/paper.pdf), especially Propositions 5.2–5.3, Theorems 7.1 and 8.1 and Corollaries 6.5 and 7.3. In particular the four-corner and four-torsion tests for additive charges, their sufficiency over $\mathbb Z/4$, the parity law for two endpoint tokens, and the growth bound for a periodic wake already appear there. Here we use explicit potentials on edge midpoints to give finite-interval bounds and a pose decoder, then discuss arbitrary separated functionals of the board and pose. The periodic bound below is included to make the connection to Jillhewar's results precise.

## 1. The two endpoint profiles

A state just before a read consists of the black set $B$, the position $P$ of the ant and its incoming unit direction $h$. Write
```math
 m=2P-h=(u,v).
```
This is twice the midpoint of the incoming edge. Exactly one coordinate is even. Define two residue profiles, with all values read modulo four,
```math
 r_j(m)=
 \begin{cases}
 \operatorname{sgn}(v-2j),&v\ne 2j,\\
 2\mathbf1_{\{u\equiv1\pmod4\}},&v=2j,
 \end{cases}
 \qquad
 c_i(m)=
 \begin{cases}
 -\operatorname{sgn}(u-2i),&u\ne 2i,\\
 2\mathbf1_{\{v\equiv1\pmod4\}},&u=2i.
 \end{cases}
```

**Finite-interval identity.** For endpoint states indexed $s,t$ put $\delta(x,y)=\mathbf1_{B_t}(x,y)-\mathbf1_{B_s}(x,y)$. This has finite support. For each row and column separately,
```math
 \begin{aligned}
 \sum_x(-1)^x\delta(x,j)&\equiv r_j(m_s)-r_j(m_t),\\
 \sum_y(-1)^y\delta(i,y)&\equiv c_i(m_s)-c_i(m_t)
 \end{aligned}\pmod4. \tag{1}
```

Here is a check at a single read at $(x,y)$. The ant uses one horizontal and one vertical edge. Let their sides relative to that site be $a=\pm1$ for east or west and $b=\pm1$ for north or south. Write $H=(2x+a,2y)$ and $V=(2x,2y+b)$ for the corresponding doubled midpoints. A white read adds one black cell and turns right. A black read subtracts one and turns left. Thus for a step from $V$ to $H$ the change in the bit is $-ab$. For a step from $H$ to $V$ it is $ab$.

For either component $\Phi$ of the profiles the required equation is
```math
 \Phi(H)-\Phi(V)= ab\,w(x,y) \quad\bmod 4, \tag{2}
```
where $w$ is the weight on the left of (1). For row $y$ the left side of (2) is $2\mathbf1_{\{2x+a\equiv1\}}-b$. It equals $ab(-1)^x$ modulo four, because the indicator is one exactly when $a=(-1)^x$. For column $x$ the left side is $-a-2\mathbf1_{\{2y+b\equiv1\}}$, which equals $ab(-1)^y$ by the same test. All other rows and columns have zero change. Summing the one-step formulas gives (1).

Modulo two the profiles are constant except for the one exact line containing the edge midpoint. The reduction of (1) is the row–column boundary rule of [Jillhewar, Theorem 8.1](https://atharva12456.github.io/langtons-ant-highway/paper.pdf#page=16). The signs and the distinction between the values $0$ and $2$ retain information lost by that reduction.

## 2. A sharp finite-distance bound

Let $S=B_s\mathbin\triangle B_t$ and let $\ell(q)$ be the least absolute value of an integer congruent to $q$ modulo four. For each $j$,
```math
 \#\{x:(x,j)\in S\}\ \ge\ \ell\big(r_j(m_s)-r_j(m_t)\big). \tag{3}
```
The same holds for columns and $c_i$. Indeed every changed bit contributes either $1$ or $-1$ to the line sum. In particular, any row strictly between the two actual edge midpoints contains at least two changed cells. At equality their signed contributions $(-1)^x\delta(x,j)$ agree. In a row not containing any removed black cell these two cells have abscissas of the same parity. Identical statements with the axes exchanged hold for columns.

**Theorem.**
```math
 \boxed{\quad |B_s\mathbin\triangle B_t|
       \ \ge\ \|m_t-m_s\|_\infty
       \ =\ \|2(P_t-P_s)+h_s-h_t\|_\infty .\quad} \tag{4}
```

When $v_s\ne v_t$, each even integer strictly between $v_s$ and $v_t$ contributes two to the sum of the right sides of (3), and each even endpoint contributes one. The sum is exactly $|v_t-v_s|$. When the two coordinates agree this lower bound is zero, with a possible extra contribution of two on the common row. Summing the column inequalities gives the other coordinate bound.

For equality at any prescribed length $n$, start north at the origin and take $n$ steps alternately east and north. Put black cells exactly at the sites encountered on the odd read indices of this path. All $n$ visited cells are distinct and change colour. The doubled midpoint advances by $(1,1)$ on every step. The seed in this sharpness example can depend on $n$.

If $B_s$ is finite, then
```math
 |B_t|\ \ge\ \|m_t-m_s\|_\infty-|B_s|
     \ \ge\ 2\|P_t-P_s\|_\infty-2-|B_s|.
```
On a periodic tail with period $p$, heading restored, displacement $d$ and net black growth $g$, apply (4) over $n$ periods. This gives
```math
 2n\|d\|_\infty\le |B_s\mathbin\triangle B_{s+np}|
 \le 2|B_s|+ng.
```
Consequently $g\ge2\|d\|_\infty$, recovering [Jillhewar, Corollary 7.3](https://atharva12456.github.io/langtons-ant-highway/paper.pdf#page=12). In particular no finite trajectory can take a finite state to a nonzero translate of the entire state. Such a segment would repeat by translation with zero growth. The signed periodic residue conditions in that paper's Theorem 7.1 give additional information about separate wake classes.

## 3. Pose recovery and the absence of repeated boards

**Theorem.** Given the state at time $s$ and just the colouring at time $t$, the position and heading at $t$ are uniquely determined. It suffices to know which cells changed in each direction and the pose at $s$.

Compute $r_j(m_t),c_i(m_t)$ by (1). If a row profile takes an even value, the unique row $j$ where it does so gives $v_t=2j$. Otherwise the profile switches from $+1$ at $j$ to $-1$ at $j+1$ for a unique $j$, giving $v_t=2j+1$. Reverse the sign of the column profile and apply the same rule to get $u_t$. By (4) a search of radius $|S|$ in doubled midpoint coordinates suffices. Sparse decoding with a hash table thus takes $O(|S|+1)$ expected arithmetic operations, independently of the absolute coordinates.

The doubled midpoint leaves two candidate poses. In each, the heading points from one end of that edge to the other, and the latter end is the position. Exactly one satisfies the invariant
```math
 \kappa=P_x+P_y+|h_x|\pmod2,
```
since position parity and axis parity both change at each step, while the two candidate endpoints have opposite position parities. This proves uniqueness. The decoder only tests necessary conditions for a genuine pair of times. It does not infer a transition merely from compatible endpoint data.

**Corollary.** No orbit repeats an entire colouring at distinct times, even on an infinite initial colouring. Otherwise the pose would agree as well, giving a bounded periodic trajectory. To see the impossibility directly, take a recurrent site of largest $x+y$ on such a trajectory. Every visit to it must come from and leave towards a smaller level. The arrival axis there is fixed by $\kappa$. Hence the incoming direction, outgoing direction and turn are all fixed, contradicting alternating reads at the site.

## 4. Separated conserved quantities

For an abelian group $A$ consider a quantity
```math
 H(B)+F(P,h)
```
conserved at every step on **all** finite boards and poses. The function $H$ is initially arbitrary. We spell out how (1) gives a normal form, using the additive-charge conditions of [Jillhewar, Proposition 5.3](https://atharva12456.github.io/langtons-ant-highway/paper.pdf#page=8). That proposition gives necessity for general $A$, sufficiency over $\mathbb Z/4$, and the separation of the two coordinates over $\mathbb F_2$.

**Classification.** Up to a constant on boards,
```math
 H(B)=\sum_{(x,y)\in B}w(x,y),\qquad
 w(x,y)=(-1)^{x+y}(\alpha_x+\beta_y),\qquad
 4\alpha_x=4\beta_y=0. \tag{5}
```
Conversely every such choice admits a pose correction. All pose corrections for fixed $w$ differ only by a constant on each value of $\kappa$. The same classification holds on one fixed parity component if conservation is required there for all boards and all its poses.

First fix a site $z$ and an allowed incoming heading. For all boards omitting $z$, the white step gives the same value for $H(B\cup\{z\})-H(B)$, because the two poses are fixed. Call it $w(z)$. Adding cells one at a time proves additivity.

On a fixed component $\kappa$, the pose is equivalent to the edge midpoint, as in Section 3. Write the correction as $\Phi(m)$. At each site every pair $a,b$ of incident sides occurs for some incoming heading and colour. Its equation is precisely (2), now in $A$. Going around the four incident midpoints of one site gives $4w(x,y)=0$. Indeed the difference of the two horizontal corrections computed via the top vertical edge is $2w$, and via the bottom edge it is $-2w$. Going around the four edges of a unit lattice square gives
```math
 w(x,y)+w(x+1,y)+w(x,y+1)+w(x+1,y+1)=0.
```
Multiplying by the checkerboard sign gives vanishing mixed difference for $f(x,y)=(-1)^{x+y}w(x,y)$. Hence $f(x,y)=f(x,0)+f(0,y)-f(0,0)$ on the whole lattice. This proves (5) with $\alpha_x=f(x,0)$ and $\beta_y=f(0,y)-f(0,0)$.

For the converse fix a reference doubled midpoint $m_*$. An explicit correction is
```math
 \Phi(m)=
 \sum_i(-1)^i\big(c_i(m)-c_i(m_*)\big)\alpha_i
 +\sum_j(-1)^j\big(r_j(m)-r_j(m_*)\big)\beta_j .
```
The differences have finite support. Multiplication by a residue modulo four is well defined on elements annihilated by four. Equation (1) proves conservation. Two corrections differ by a function constant across every pair of perpendicular edges sharing a vertex, and this graph of edges is connected. This gives precisely the stated ambiguity.

In particular, replacing rows by diagonals gives no further independent charges of this form. For instance $w(x,y)=(-1)^{x+y}f(x+y)$ forces $f(k+2)-2f(k+1)+f(k)=0$, so $f(k)=A_0+kA_1$ with $4A_0=4A_1=0$. The same calculation holds for $x-y$. This statement concerns single-site weights plus a pose correction. It makes no restriction on identities using the order of visits, such as the geometric arguments of [Jillhewar, Section 9](https://atharva12456.github.io/langtons-ant-highway/paper.pdf#page=17).

## 5. Even global monotonicity forces conservation

**Theorem.** Let $H$ be any real function on finite boards and $F$ any real function of the pose. If $H(B)+F(P,h)$ is nonincreasing on every single step from every finite board and every pose, then $H$ is constant and $F$ is constant on each parity component. The same holds for nondecreasing quantities.

Take four lattice sites $Q$ forming a unit square. There are four white turns forming a clockwise cycle of poses around the square and four black turns forming the reverse cycle. For each $z\in Q$ choose any finite background $B_z$ omitting $z$. Apply the white inequality at $z$ on $B_z$ and the black inequality at $z$ on $B_z\cup\{z\}$, with the corresponding cycle poses. The pose increments sum to zero in each cycle. The board increments at each site are opposite. Thus the sum of the eight nonpositive increments is zero and each is zero.

Every individual step occurs as one of these inequalities. Complete its turn to a square with three further identical turns and choose its background as above. The argument compares separate one-step inequalities, which is why all backgrounds may be chosen independently. We have proved conservation. By (5) all real weights vanish, so $H$ is constant, and the assertion about $F$ follows.

This proof uses both cycles of poses, hence both parity components. That qualification is essential. The increasing clock of [Hao Ke, Theorem 2.1](https://www.kehao.me/papers/langtons-ant-clock/paper-v0.4.1.pdf#page=2) is separated on each fixed component, with opposite signs on the board term in the two components. It assumes monotonicity on **all** boards. [Jillhewar's Proposition 4.4](https://atharva12456.github.io/langtons-ant-highway/paper.pdf#page=7) treats a specific family of graph statistics along just the blank orbit. The present result concerns arbitrary separated functions under a different hypothesis. It permits no inference of monotonicity or its failure on the restricted eight-legal or nine-legal trajectories.

## Reproduction

No search is needed for these proofs. For sign checks and a working decoder run

~~~sh
python -B sections.py
~~~

The script checks the four residue classes in each coordinate, both colours and all headings. It decodes 25,000 physical prefixes through length 12 across two starting sites and all headings, counting the empty prefixes. It also checks all $4^9$ weights on a three-by-three array, of which $4^5$ obey the four-corner condition.

