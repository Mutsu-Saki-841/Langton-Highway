# Independent audit of two nonlinear clock extensions

This note concerns [PLAQUETTE](../rectangle/PLAQUETTE.md) and [LINES](../rectangle/LINES.md), with their shared [even-interaction](../rectangle/EVEN.md) and [plane-field](../rectangle/FIELD.md) arguments. The companion [mixed check](mixed.py) verifies the algebra in [TRIPLES](../rectangle/TRIPLES.md) and its [combined extension](../rectangle/MIXED.md).

Run the independent checks from this directory with Python 3.10 or newer.

~~~sh
python -B audit.py
python -B mixed.py
~~~

No source code or numerical table from the two original checkers is imported. The [audit](audit.py) uses the following three tests.

* Each of the five positivity identities in PLAQUETTE §4 is an identity of rational functions in $U,V$. The script works over $\mathbb Z[U,V]$, storing numerator and denominator separately without cancellation. It checks exact coefficient equality after cross multiplication, and checks positivity of every nonzero coefficient of the five displayed right-hand sides. It also checks the two endpoint evaluations, the axis and the relation of the linear symbol at $k=1$ to the critical curve. All denominators at the interior direction are nonzero because $a,b>1$ and $xy<1$. At the horizontal axis $0<x<1=y$, the same formulas remain defined.
* On the $24\times18$ torus the code walks the shortest east tile, constructs the reflected row, and enumerates all four possible missing corners at every anchor. The signed sums are $(-5,5,5,-5)$. Ten disjoint pair choices cancel them. Four individual perturbations each couple to exactly the promised single coefficient.
* For LINES it enumerates every spin assignment to the two peak blocks with their prescribed products. It checks **all** consecutive odd row and column products of length at least three that can have nonzero mean, for $1\le k\le16$, $K\in\{2,3,8,32\}$ and both choices of each product sign. Other free spins are independent and unbiased. These 256 cases include both possible crossings at $k=1,2$. They are a test of the analytic proof of the general case.

## Details affecting the scope

The starting position and heading can be arbitrary within the chosen invariant class. The endpoint correction has a uniform bound at each fixed position over all initial states and histories. The completion and the translated snake both use this quantifier. All test paths have distinct read sites. Only finitely many free spins need a nontrivial law for any single completed path, even when the even interactions lack a common diameter. A common diameter for those interactions enters the deduction for the **range** on a finite rectangle.

In the interval proof an axis perpendicular to the other block can contain just one of its spins. If the two blocks meet at one spin, sample that sign first. The conditional product construction still gives the required marginal on each axis. In the plaquette proof the two inner chains coincide at $k=1$. They must then be varied as a single chain. On the axis the second tetrahedron inequality has positive slack because
```math
 \begin{aligned}
 (1+x)(1+x+b_*-c_*)&=2x(2-x),\\
 (1+x)(1+x-b_*+c_*)&=2(1+2x^2).
 \end{aligned}
```
The common inner-chain variation increases both $b_*$ and $c_*$ equally, opening the first inequality while preserving this slack.

The angular limits use fixed finite paths before sending arm length to infinity. Dividing each plaquette score by its own $T_k$ **before** taking the convex combination is essential. Only finitely many widths are mixed in each angular neighborhood. A change to an interaction under completion must be within a fixed distance of an extra read. Thus the exponential norm-drop estimate still applies with an additive constant depending only on the local interaction type. Reanchoring a reflected interaction contributes a bounded positive translation factor on the chosen neighborhood. The signed mean uses continuous unperturbed parameters. The absolute-value gains use the positive-part estimate, which is uniform over admissible free-spin laws, so the optimizing signs can vary discontinuously with the anchor.

The polynomial identities are exact. The finite geometric examples supplement the general arguments and do not constitute full proof-assistant formalizations of these theorems.


## Mixed interactions

The second script uses only the local polynomial routines from the first. It reconstructs the rational symbols in $U,V$, checks the nine clearing factors by exact cross multiplication and expands both substitutions at every monomial. The eight sign counts from the connected-triples argument agree in both regions. The ninth polynomial for the longer intervals has degrees $(7,7)$ and gives 112 and 176 positive monomials, respectively. Region I has both endpoint powers of the second substitution parameter. Region II has a positive constant coefficient.

For the mixed geometric argument the two nonzero five-site horizontal terms use three reads on row $-1$ and the adjacent pair of exterior signs. At width $k=1$ the right pair has just one vertex in the old graph, so only the left term remains. For every other occupied row, two distinct visited runs have an intervening sign independent of the other spins on that row. One run alone has size two and at most two correlated exterior signs on either side. A contributing odd product of length at least five cannot use such a row before the new signs are assigned. On the two new segments the common spin at a crossing can be sampled uniformly conditional on all the prescribed products and the old spin graph. Each designated line then has the desired whole-line marginal. A different line sees at most one new spin. Its conditional mean is zero. The new sites all have coordinate sum at least three and so no square meeting a read can contain them.
