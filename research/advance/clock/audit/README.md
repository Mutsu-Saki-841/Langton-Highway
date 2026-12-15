# Independent audit of the $18\alpha^n$ square bound

Run `python -B replay.py` in this directory with Python 3.10 or later. The sole input is [blocked.txt](../blocked.txt). The script does not import the main verifier or read previously computed labels or bounds. Its output is recorded in [check.txt](check.txt). All arithmetic in the quadratic field uses triples of integers representing $(a+b\sqrt{17})/d$, with positive denominator. Comparisons use squared integers with the signs of $a,b$ accounted for first. Floors use exact bisection.

## Language and state labels

A bit records the sign of the step in $x+y$. Given the first axis, reconstruct all edge vectors by alternating axes. The determinant of consecutive edges records the read colour. For both choices of the first axis, each of the 29 listed words forces two equal consecutive reads at a site. The lengths 6, 10, 14 and 18 occur 8, 14, 5 and 2 times respectively.

Set $\alpha=(3+\sqrt{17})/4$. For a transition appending sign $b$ to a state ending with sign $a$, let $g=ab$. Build the failure automaton of the forbidden words. Verify every transition against a direct longest-suffix comparison. Starting from the value $-\alpha-1/2$ for a constant negative tail, minimise synchronously over extensions of increasing length to such a tail. On stopping, verify all 228 inequalities
```math
 z=\alpha^b h_j-h_i-g\ \ge\ 0 .
```
Every one of the 154 states has a label. Exactly 156 inequalities are tight. The actual range is $[(-5-\sqrt{17})/4,(9+\sqrt{17})/4]$, contained in $[-5/2,7/2]$.

For the two orientations of the diagonal, build **one** failure automaton for the union of the word list with its bitwise complement. This has 38 forbidden words. Each proper prefix projects into the first automaton by scanning the prefix, and into the other copy by scanning its complement. The map to ordered pairs is injective. For every possible next bit we check that the transition exists precisely when both projections permit it and that the targets commute with projection. The union automaton has 212 nonempty states and 306 transitions. The initial single bit is the incoming sign.

## All heights

Let $B=(1000,837,407,-93,-265,-35,265,175)$, $D=3000$ and $r(s)=\max(-7,\min(7,s))$. For a paired edge write $z_+,z_-$ for its two leading slacks. A correction $c$ on the joint state and clipped height suffices if
```math
 \alpha^s z_+ + \alpha^{-s}z_-+
 \frac{gB_{|r(s)|}}{500}
 +\frac{c(j,r(s+b))-c(i,r(s))}{D}
 \ \ge\ \frac13.
```
These terms are the change of the two leading labels with the field subtracted, including the finite correction. The field at height $s$ is $\alpha^s+\alpha^{-s}-B_{|r(s)|}/500$. The sign of the change of the subtracted board term is $-g$ times this field.

For fixed $b$ partition the integers into 16 classes by the pair $(r(s),r(s+b))$. For the 14 singleton classes use both exponentials. The two classes with equal clipped endpoints extend to infinity. Drop the decaying nonnegative term and evaluate the increasing one at the smallest absolute height, 7 for an outward step and 8 for an inward step. All classes have representatives between $-8$ and $8$.

After multiplication by $D$, round the available margin down. Add a zero-cost edge from each vertex to an auxiliary sink. Relax distances to this sink using a queue of predecessors. This constructs integer corrections in $[-25455,0]$ for 3,180 vertices. The script checks all 4,896 inequalities both after rounding and directly in the quadratic field. Exactly 2,160 of the unrounded lower-bound inequalities are equalities.

For reproducibility the script hashes the list of corrections in lexicographic order of the union prefix, then increasing height from $-7$ to $7$. Each ASCII line consists of the prefix, the height and the signed integer correction, separated by spaces and terminated by LF.

## From the clock to the side length

Use $s=x+y-(n-1)$ in an $n$ by $n$ square. A central band of half-width $m$ leaves two corner triangles of side $a=n-1-m$. For $a\le6$, independently enumerate layers of reachable states in each triangle, merging equal partial boards with equal positions and headings at the same time. Two masks specify known current white and black sites. All other sites may have either colour. The last nonempty layer gives the maximum number of steps up to and including exit. Those maxima are $1,3,7,17,27,45$ for $a=1,\ldots,6$. The same method gives 1 and 6 for the first two square sizes.

Before the first central visit there are at most $e_a$ steps, where $e_a$ denotes the corner bound and $e_0=0$. After the last central visit there are at most $1+e_a$. If the centre is never visited the whole path lies in one corner until exit. Between the two visits the clock increases by at least $1/3$ per update. Its field range is bounded by the sum of the nonnegative field over all cells. Its label range between these two endpoints is at most $6(\alpha^m+\alpha^{-m})+9$. The audit sums the field directly over cells and minimises the resulting integer bounds for $3\le n\le14$.

For the tail put $m=n-7$. The correction subtracted from the symmetric field has positive total, since all the partial sums $B_0+2\sum_{k=1}^r B_{\min(k,7)}$ are positive. The uncorrected field times three sums to less than $\frac{6\alpha}{(\alpha-1)^2}\alpha^n$. Combining the other terms it is sufficient to check
```math
 \alpha^n\left[(18-18\alpha^{-7})(\alpha-1)^2-6\alpha\right]
 \ \ge\ (118+18\alpha^{7-n})(\alpha-1)^2 .
```
The script verifies positivity of the bracket and the inequality at $n=15$ exactly. The left side increases and the right side decreases thereafter. This proves the advertised uniform coefficient independently of any decimal rounding.

