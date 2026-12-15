# Arbitrary finite windows on one axis

Here every row may carry an arbitrary local interaction, with different coefficients at every position. The set of arguments on a row can have gaps. The range along the row is bounded by any fixed integer. We also allow arbitrary even interactions on the plane. This is a different result from [MIXED.md](MIXED.md), which permits odd products on **consecutive** intervals on both axes and triples on unit squares.

The key calculation is a one-dimensional transport identity. In the two-arm paths of [FIELD.md](FIELD.md) the sign changes on a row move one positive spin, move a pair, or clear two pairs. At zero linear response the weighted supply needed by the clearings is exactly what the available moves provide. An explicit distribution of moves then cancels every local row interaction at once.

## 1. Theorem

Fix one of the two coordinate axes, taken as horizontal by rotation. With $e=(1,0)$ and an integer $m\ge2$, let
```math
 {\cal S}_m=\{S\subseteq\{0,\ldots,m\}:0\in S,\ |S|\ge3\text{ odd}\}.
```
Use the spin convention and general even interactions of [EVEN.md](EVEN.md), §1. Add to that clock
```math
 \tfrac12\sum_{p\in\mathbb Z^2,\ S\in{\cal S}_m}
 C_S(p)\bigg(\prod_{i\in S}r_{p+ie}-\prod_{i\in S}r^0_{p+ie}\bigg).
```
All coefficients are arbitrary fixed functions of the two coordinates. Expansion in square-free products shows that this includes the sum of arbitrary real functions of the spins on horizontal windows of length $m+1$. Terms with just one spin are collected into $F$, and each odd product is collected at its leftmost site. As before, each even interaction is on a finite set, each site occurs in only finitely many interaction sets, and the correction is bounded at each fixed ant position uniformly over all boards and histories.

Suppose this clock increases by at least one per step from every finite-support initial board at every starting site and heading compatible with a chosen invariant $\kappa$. For $u,v>0$ and $D_R=[-uR,uR]\times[-vR,vR]\cap\mathbb Z^2$,
```math
 \liminf_{R\to\infty}\frac1R\log
 \sum_{p\in D_R}\bigg(1+|F(p)|+\sum_{S\in{\cal S}_m}|C_S(p)|\bigg)
 \ \ge\ \Lambda(u,v),
 \qquad
 \Lambda(u,v)=\min_{\substack{a,b>1\\(a-1)(b-1)(a+b+3)=4}}
                    (u\log a+v\log b). \tag{1}
```
With uniformly bounded diameters of the even interactions, the same rate lower-bounds the range over initial boards supported in $D_R$ at a fixed central pose. The pure [product clocks](CRITICAL.md) attain the rate. The range argument of [LINES.md](LINES.md), §1, works unchanged using one shape at a time and taking residues modulo $2m+3$. In particular the uniform law on a selected set with prescribed product has zero expectation on every nonempty proper subproduct, including subproducts with gaps.

## 2. Initial positive growth

Use the simple-path inequality (2) of [LINES.md](LINES.md) for the shapes here. Any free-spin law invariant under simultaneous negation is allowed. It suffices to specify spins on the finite union of all interactions meeting the completed path.

Use the snake of that note, §3, with tile width $w=2m+12$ and height $h=2m+11$. The eastward baseline is the same shortest path `111100011` at tile origin $(0,2)$, followed by the regular tail to $(w-1,2)$. All its sites have heights between 0 and 4. **Change the westward baseline.** Reverse the order of the eastward reads and reverse all steps, then reflect the heights by $y\mapsto4-y$ inside the tile. It enters at $(w-1,2)$ facing west and ends by leaving $(0,2)$ westward. As previously, if necessary reverse the entire completed path to have the chosen $\kappa$. Reversal preserves every sign product, and the height reflection negates it. Therefore the periodic interior has zero signed sum for each horizontal odd shape individually under independent uniform free spins. Indeed the transformation $(x,y)\mapsto(x,4+h-y)$ modulo the period $(w,2h)$ preserves the occupied set and negates the products without reversing the order in a row.

For each $S\in{\cal S}_m$ perform a separate experiment. In each eastward tile the visits on row 4 are at columns 1 and 2. At the right visit $p=(2,4)$ give the free spins on
```math
 p+(S\setminus\{0\})e
```
uniform signs conditional on a chosen total product. All other free spins are independent uniform signs, with the prescribed sets independent of one another. These sets are disjoint and more than $m$ apart along a row. A new score term must contain the entire prescribed free set, no other free site, and exactly one of the two visits. Thus it is either the desired shape at $p$, or the shape
```math
 S^+=\{0\}\cup\{1+i:i\in S\setminus\{0\}\} \tag{2}
```
at the preceding visit if $\max S<m$. Its span $\max S^+$ is one larger. Choose the product sign to gain the absolute value of the combined score, at least the target absolute coefficient minus the possible larger-span absolute coefficient.

Over all residue translations and with the extra copy translated one global east step as in [LINES.md](LINES.md), §3, this gives the following estimate. With $G(z)=F(z)+F(z+e)$ and $M_*(B)$ the mass in (1) on $B$ using $G$ in place of $F$, the sum in the common interior $I$ of the absolute coefficients of any given span $j$ is at most
```math
 O(1)+O(M_*(O\setminus I))+
 O\bigg(\sum_{p\in I,\ \max S=j+1}|C_S(p)|\bigg)
```
where $O$ denotes the outer square of that construction. Use margin $4(w+2h+m)$ for the anchor shifts. Reflections of the whole square permute shapes of each span, and the extra copy replaces the signed linear boundary residual by the same residual on $G$. Induct down from $j=m$. This bounds the entire nonlinear odd mass on $I$ by the first two terms.

For the separate experiment maximizing linear scores, use the original horizontal mirrors of the four alternatives of [EVEN.md](EVEN.md), including the fixed tails as in [LINES.md](LINES.md). Their linear baseline cancels. Bound all other odd terms by their absolute mass on $O$. The preceding estimate absorbs the interior part. The same length count and placement argument now give strictly positive lower exponential growth.

## 3. A weighted transport lemma

Write a row as signs with $1$ denoting a positive spin and $0$ a negative spin in the following descriptions. The events have fixed signs at the sites listed, called the touched sites. An event flips these signs. All other sites are free, including every gap. The leftmost touched site is its anchor.

| Type | Touched sites relative to anchor | Change |
|---|---|---|
| $P$ | $0,1$ | $10\to01$ |
| $Q_j$ | $0,1,2j,2j+1$, $j\ge1$ | move a pair $11$ right by $2j$ |
| $R_k$ | $0,1,2k+1,2k+2$, $k\ge1$ | clear both pairs $11$ to zeros |

For an odd shape $S$, including the singleton, and an event at zero with row states $s,s'$ before and after, define its response at ratio $a>1$ by
```math
 H_S=\tfrac12\sum_{n\in\mathbb Z}a^n
 \left(\prod_{i\in S}s_{n+i}-\prod_{i\in S}s'_{n+i}\right), \tag{3}
```
with **signs** $s_i=\pm1$ in this formula. The sum has finite support in $n$. Translating the entire event and its free signs by $z$ multiplies the response by $a^z$. For a singleton these responses are $1-a$, $(1+a)(1-a^{2j})$ and $(1+a)(1+a^{2k+1})$ in the listed order.

**Lemma.** Suppose finitely many event types have nonnegative masses $p,q_j,r_k$, with $p,r_1>0$, and their singleton responses sum to zero with these masses. There are probability laws of the free signs conditional on each positive-mass type such that
```math
 p\,\mathbb E H_S(P)+\sum_j q_j\,\mathbb E H_S(Q_j)
      +\sum_k r_k\,\mathbb E H_S(R_k)=0 \tag{4}
```
for every odd shape of span at most $m$. Each law may be taken invariant under simultaneous negation of its free signs. The law at $P$ gives positive probability to every assignment on
```math
 U=\{-m,\ldots,-1,\ 2,\ldots,m+1\}. \tag{5}
```

### Moving pairs from the left

First prove (4) without the last positivity requirement. Define
```math
 c_1=p/(1+a),\quad c_{2j}=q_j,\quad
 B=\sum_k r_k(1+a^{2k+1})=\sum_l c_l(a^l-1),\quad
 D=\sum_l c_l a^l .
```
The middle equality is precisely singleton cancellation. For a clearing $R_k$ at zero, first bring a pair of positive signs from arbitrarily far left to $2k+1,2k+2$ on a negative background. Leave that pair fixed and bring another to $0,1$. Clear the four sites. To bring a pair to sites $z,z+1$, work backwards from target $z$. Take independent lengths $L_i$ with
```math
 \Pr(L_i=l)=c_l a^l/D.
```
The $`n`$th backward step identifies the move of a pair from $z-L_1-\cdots-L_n$ to a position $L_n$ farther right. Interpret the moves in the forward direction. A length $2j$ is a single $Q_j$. A unit move from $i,i+1$ to $i+1,i+2$ consists of $P$ at $i+1$ and then $P$ at $i$, of total weight $(1+a)a^i$. The moving sites are disjoint from the already delivered right pair on the second leg.

Let $\gamma=\mathbb E a^{-L_i}=\sum_l c_l/D<1$. The expected total weight of pair moves of length $l$ on one leg is
```math
 \sum_{n\ge1}\mathbb E
 \big[{\bf1}_{L_n=l}a^{z-L_1-\cdots-L_n}\big]
 =a^z\,\frac{c_l/D}{1-\gamma}=a^z c_l/B .
```
After adding the two targets of each clearing, with weights $r_k$, this gives pair-move masses $c_l$, hence exactly $p$ and $q_j$ for the individual events. The clearing masses themselves are $r_k$.

For each event take its free signs relative to its own anchor and weight its occurrence by the exponential of the anchor, including the clearing weight $r_k$ once. More explicitly the event at anchor $i$ in the construction for $R_k$ has measure $r_k a^i$ before averaging over lengths. Aggregate these finite measures separately by type and divide by their respective total masses. They give the laws in (4).

To see the cancellation, use the weighted sum of the row monomial with the all-negative value subtracted. This is finite for each row state just used, which has only finitely many positive signs. Along each finite part of a leg the changes telescope. A pair at a site moving to minus infinity changes that sum by $O_{S,a}(a^z)$ at position $z$, which tends to zero. Thus the two full legs and clearing telescope to zero, including the right pair held fixed during the second leg. Absolute convergence also follows from the finite weighted event masses and bounded responses of fixed shapes at anchor zero. No assumption about an actual infinite ant path is used. These are auxiliary row identities.

### Full support at the single move

For each prescribed assignment of (5) choose a finite set of positive sites agreeing with it, containing 0 and excluding 1. Add at most three further sites outside the prescribed region to make the count a multiple of four. Starting from the negative background supply these signs one at a time by $P$ moves from minus infinity, placing the rightmost first. Now execute $P$ at zero with the required free signs. Using only $P$, move the positive signs to the right in decreasing order of their current positions, to fill disjoint translates of $`\{0,1,3,4\}`$ with anchors beyond the current rightmost positive site and spaced by five. Clear each group by $R_1$. The weighted masses are finite and every shape response telescopes to zero as before.

Give a sufficiently small positive weight to each of these finitely many constructions. Subtract their aggregate $P$ and $R_1$ masses from $p,r_1$, leaving both strictly positive. The remaining masses still have zero singleton response. Apply the pair construction to them and add back the reserved measures. Each required assignment at $P$ now has strictly positive probability.

Finally average each law with its image under negation of all the free signs. In an odd shape contributing to (3) the number of touched sites is odd, so the number of free signs is even. Hence this symmetrization preserves all the responses and the positivity at $P$. The lemma follows.

## 4. Matching the row events to the ant

Assume (1) fails. Use the joint normalization $Z_j$ and angular average $\langle\cdot\rangle_j$ as in [LINES.md](LINES.md), §4, with the absolute mass of all the shapes here. The translation estimate (9) of [FIELD.md](FIELD.md) holds separately for each coefficient field and its absolute value. For fixed orientations and widths use the negative core from $(0,0)$ to $(k,-k)$ and the two positive arms of that note. In local coordinates the following calculation omits the common orientation sign $\omega$.

At a non-axis direction take the first local axis along the chosen interaction axis and select both coordinate signs so the local translation ratios are $a,b>1$. Put $x=1/a,\ y=1/b,\ q=xy,\ t=a/b,\ T_k=\sum_{i=0}^k t^i$. Choose two widths $1,k$ with opposite signs of the linear symbol $B_k/T_k$ as in [FIELD.md](FIELD.md), §6. This is possible by subcriticality. Use a convex mixture with strictly positive weights $\theta_i$ giving zero linear symbol. In a small angular neighborhood these weights can be chosen continuously with the same property.

For width $i$ the row at height zero has type $P$ with anchor $-1$. At height $-j$ the anchor is $-j-1$. The event there is $Q_j$ for $1\le j\le i$, and $R_i$ for $j>i$. This is exactly the occupied-row list in [PLAQUETTE.md](PLAQUETTE.md), §3. Thus after the spatial translation multipliers and division by $T_i$ the mixture has event masses
```math
 p=\sum_i \theta_i x/T_i,\qquad
 q_j=q^j\sum_{i\ge j}\theta_i x/T_i,\qquad
 r_i=\frac{\theta_i x q^{i+1}}{T_i(1-q)}. \tag{6}
```
Here $q_j$ is a mass, while $q$ is the geometric ratio. The zero linear symbol is exactly the hypothesis of the transport lemma, and $p,r_1>0$.

At the central direction use the lemma and choose the free signs on different rows independently using the laws for the row types. The joint law is symmetric under simultaneous negation. It cancels every signed odd symbol by (3)–(6). If the local first axis points in the negative physical direction, a shape is read in the reflected order with a fixed reanchoring translation. All those shapes are included in the lemma, and the reanchoring only contributes a common positive multiplier for each shape.

### The two axis cases

At an axis choose the first local coordinate along the direction, so $a>1,b=1$ at the center. Use width 1 with both choices of sign for the second axis. The two signed linear symbols have opposite strict signs and equal magnitude there. Mix them equally at the center and choose positive continuous mixture weights in a neighborhood so the total linear symbol remains zero.

If the interaction axis is the first local coordinate, take independent uniform free spins. The two orientations have identical row responses apart from $\omega$ at the central direction. They therefore cancel for every shape and the $P$ law has full support.

If the interaction axis is the second local coordinate, read the event list on columns instead. The reflection $(i,j)\mapsto(1+j,i-1)$ exchanges rows and columns while preserving the width-one path and local signs. The ratio **along** the events is now 1 and the ratio in the transverse direction is $a$. The two orientations use opposite orders on the interaction axis. For $P$ take independent uniform free signs. Its expected odd responses vanish because there are only two touched sites and the singleton also has zero response at ratio 1. For $Q_1$ use all-negative free signs, symmetrized with all-positive signs. The before and after rows for the all-negative choice are translates of one another, so their difference sum (3) at ratio 1 is zero. Symmetrization preserves it. For $R_1$ take independent uniform free signs. Its touched set $`\{0,1,3,4\}`$ is symmetric under order reversal and all its touched signs are positive. Hence its responses at ratio 1 are identical in the two orders. The common transverse weights are unchanged and $\omega$ reverses, so every remaining response cancels. Again the $P$ law has full support.

## 5. From a central cancellation to absolute mass

It remains to justify using the exact cancellation on a whole angular neighborhood. It is enough to have built the transport laws at **one** central direction. Hold the free laws fixed at first and vary the angle with the continuous linear mixture just defined. Every residual nonlinear symbol depends continuously on direction. Each row type uses a finite set of signs near its touched sites. The infinite arms contribute geometric tails with ratio $1/(ab)<1$ uniformly in a sufficiently small neighborhood.

Fix one constituent of the mixture with positive weight and its $P$ event. In the coordinates **along this event** index the free sites by (5). For each shape $S$ in those coordinates define $`J_S=\{1+i:i\in S\setminus\{0\}\}`$ and change the probability at assignment $s$ by
```math
 2^{-|U|}\,\delta_S\prod_{i\in J_S}s_i . \tag{7}
```
The changes for different $S$ can be added. Every $J_S$ is nonempty and even, so this preserves total probability and simultaneous-negation symmetry. For sufficiently small changes all assignment probabilities remain positive by the full support condition. Only the marginal on $U$ matters. The remaining free sites of the event line can be taken independently uniform.

By orthogonality of the sign products, (7) changes only the moment for $J_S$, by $\delta_S$. A contributing odd shape using exactly that free set has just one of the two visits. The right visit gives shape $S$ and the left gives only the larger-span possibility $S^+$ of (2). This includes all tested shapes because (5) contains every possible free site of a shape meeting the event. The matrix taking the perturbations to changes of signed nonlinear symbols is therefore triangular in order of span, after indexing the original shapes in the orientation of this event. Its diagonal entries are nonzero. Each is a visit sign times a positive translation multiplier and the positive normalized mixture weight. Reversing an axis just permutes shapes within a span and reanchors them.

Solve this finite triangular system to cancel all residual signed nonlinear symbols. The solution is continuous in direction and zero at the central direction. Shrink the neighborhood so the resulting $P$ marginal still has a uniform positive lower bound on every assignment. This change does not affect the linear symbol.

### Passing to finite tests

Use $K$ pairs of reads on each arm and the bounded-endpoint completions of [FIELD.md](FIELD.md), §5. Keep the specified free-spin laws only on sites within sup distance $K/2$ of the core start, by their finite marginal. Use independent uniform free signs outside. Each event line is sampled independently and the total law is symmetric. The completion avoids the smaller box for large $K$. Only finitely many spins are required, since we may take all other sites outside the interactions meeting the completed path to be white.

Let $Y_K$ be the normalized mixture of signed scores without length. For nonnegative continuous angular tests $\phi$ supported in the neighborhood,
```math
 \limsup_j\langle\phi (Y_K)_+\rangle_j\le C_\phi e^{-cK},
 \qquad
 \lim_{K\to\infty}\limsup_j|\langle\phi Y_K\rangle_j|=0 . \tag{8}
```
The first estimate is the argument of [LINES.md](LINES.md), §4, because changes on completing the path are within fixed distance $m$ of extra reads. It holds uniformly over all the free laws. For the second estimate first take the angular translation limit at fixed $K$. All coefficient multipliers in the unperturbed mixture are continuous. The finite symbols converge uniformly to the zero symbols just constructed as $K$ grows, since only geometric tails and terms a bounded distance from the cuts are missing.

Now vary one moment in (7) up or down by a fixed small amount at each start, choosing the sign giving the larger score. At maximal span the gain is the absolute target coefficient at a fixed translated anchor, times a factor bounded below by a positive constant. The unperturbed signed estimate and the perturbed positive-part estimate of (8) therefore prove vanishing absolute angular means for the maximal-span fields. Undoing the fixed anchor shift is legitimate by the positive translation multiplier. At each successive smaller span the only interfering term is a larger-span coefficient whose absolute mean is already negligible. Induct down to remove all nonlinear odd fields in absolute mean. This perturbation argument needs no continuity of the maximizing sign.

With those fields negligible on every fixed test, apply the two signed linear tests of [FIELD.md](FIELD.md), §6, and the four simple linear alternatives with their mirrors of [EVEN.md](EVEN.md), §5, using independent uniform free signs. Their positive-part estimates still hold and their fixed-length nonlinear terms have negligible absolute means. This gives vanishing absolute angular means for $F$ as well. The same finite-cover contradiction to the normalization proves (1).

## Reproduction

Run `python -B row_check.py` from this directory. The [checker](row_check.py) verifies the reversed reflected snake and exact rational examples of the row transport. In each example it computes all event-context masses on the relevant windows, summing the far tails geometrically. It checks cancellation for every odd shape up to the stated span. The first example also inserts all 64 full-support cycles for span 3. The recorded output is [row-check.txt](row-check.txt). The argument for unrestricted fixed span is the transport lemma and triangular system above.
