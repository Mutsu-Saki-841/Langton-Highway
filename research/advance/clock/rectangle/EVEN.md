# Even interactions do not improve the critical exponential rate

This extends [the plane-field theorem](FIELD.md) beyond a purely additive cell field. The proof uses only paths with distinct read sites. Four explicit alternatives replace the nine paths used there. A [further extension](LINES.md) allows odd spin products on consecutive axial intervals of bounded length as well.

## 1. Class and conclusion

Fix either checkerboard invariant $\kappa$ and put
```math
 r_p=(-1)^{\kappa+p_x+p_y}\sigma_p,\qquad
 \sigma_p=1\ \text{on white},\quad \sigma_p=-1\ \text{on black}.
```
At a read of $p$ the spin $r_p$ equals the product $g$ of the incoming and outgoing step signs, and is then negated. Let $r^0$ denote the all-white spin field. Consider a clock
```math
 \frac12\sum_p F(p)(r_p-r_p^0)
 +\sum_{A}\big(U_A(r|_A)-U_A(r^0|_A)\big)+J . \tag{1}
```
Every $A$ is a finite set of sites. Each site is in only finitely many $A$. All functions are fixed, and
```math
 U_A(-s)=U_A(s)
```
for simultaneous negation of the spins in $A$. This allows all even-order spin interactions, of any finite order, position dependence and strength, including arbitrary pair interactions. The functions may differ between the two $\kappa$ classes. The correction $J$ is uniformly bounded at each fixed site over all boards and histories as in [FIELD.md](FIELD.md).

**Theorem.** If (1) increases by at least one per update on every finite-support initial board in the chosen class, then its linear coefficient $F$ satisfies the full lower bound (2) of [FIELD.md](FIELD.md) for every fixed rectangle aspect ratio. If in addition the diameters of the interaction sets are uniformly bounded, the exponential rate of the range on initial boards supported in $D_R$ with the ant at a fixed central pose is at least $\Lambda(u,v)$. The pure additive clocks attain the rate.

For the range statement take $D_{R-c}$ so that every interaction touching this inner rectangle lies inside $D_R$ by the uniform diameter bound. In the inner rectangle choose spins equal to the signs of $F$ or all their opposites. Outside the inner rectangle but inside $D_R$ use independent uniform signs, and keep the exterior white. The expected contribution of every even interaction is the same for the two choices, by simultaneous negation and the symmetry of the random signs. The expected linear contributions differ by $\sum_{D_{R-c}}|F|$. The corrections at the center differ by a bounded amount. Since $c$ is fixed this proves the asserted rate once the bound on $F$ is proved.

## 2. A test on simple paths

In any alternating-axis path with no repeated read site, assign the spins on the read sites to realize the prescribed turns. The final spins there are their opposites. Give all remaining sites of the finitely many interactions meeting the path independent uniform spins. Everything else may be white. Averaging over these boards, the expected change in each such interaction is zero. Indeed negating every free spin exchanges initial and final arguments up to simultaneous negation. The expected change of the linear part is $-\sum gF$.

This proves (3) of [FIELD.md](FIELD.md) for every path with distinct read sites. The same reversal argument switches $\kappa$ if needed. No hypothesis on uniform interaction diameter was used. We now give modifications so the entire growth proof requires only these paths.

## 3. Four alternatives

Start at the origin facing east. Use the same product-bit convention as in [FIELD.md](FIELD.md). All four paths read distinct sites in $0\le x,y\le4$ and step south from $(2,0)$.

| $c_i$ | Product bits |
|---:|:---|
| $-1$ | `11100111000110011` |
| $1$ | `111100011` |
| $1$ | `11100111000001111` |
| $-1$ | `1111110001111` |

Let $z$ denote the image of the local site $(2,2)$ under translation. With $F_{ij}=F(z+(i,j))$, the signed-count combination using the column $c_i$ is
```math
 E(z)=F_{11}-F_{01}-F_{10}-3F_{00}.
```
Under horizontal reflection, placing the lower-left corner of the resulting two-by-two stencil at the same $z$, the combination is
```math
 E'(z)=F_{11}-F_{01}+F_{00}+3F_{10}.
```
The change of sign of $g$ under reflection is included here. Consequently
```math
 E(z)-E'(z)=-4G(z),\qquad G(z)=F(z)+F(z+(1,0)). \tag{2}
```
These are direct counts using the four words. Since the positive and negative coefficients each have total magnitude two, the maximum of the four scores is at least their ordinary average plus $|E|/4$ in the first orientation and $|E'|/4$ in the other.

## 4. Positive exponential growth

Use exactly the snake of §3 of [FIELD.md](FIELD.md) with these four choices in each tile. They fit the same six-by-seven tile, including the seven additional read sites. The entire path has distinct read sites. The fixed average has the same zero-sum period. In one period, the lower-left stencil corners are $(2,4)$ and $(2,11)$, one of each orientation.

Sum the 84 translations as there. At every site $z$ with its two-by-two stencil inside the common interior $I$ there is one gain of each orientation, hence a gain of at least $|G(z)|$ by (2). The residual signed coefficient at the boundary is supported in $O\setminus I$ and has magnitude at most 84. Keep this coefficient **with its sign**. It comes only from the fixed average and the connectors, so it translates exactly under an additional shift of the whole experiment. Also perform that shift by $(1,0)$, choose the maximizers afresh, add the two inequalities and discard the gains from the shifted copy. The residual now involves $G$ in place of $F$.

Explicitly, for any coordinate reflections and translation of the square, the common interior trimmed by one further site on all sides contains only anchors $z$ whose eastward stencil is inside the original common interior. Reflection may exchange the two stencil types or reverse their common sign. To spell out the direction issue, horizontal reflection of the entire experiment just exchanges the two formulas. Under vertical reflection the difference in (2) is supported on the **upper** horizontal edge instead of the lower one, with an overall sign. Moving the anchor by one vertical step recovers $|G(z)|$ in the trimmed interior. Thus with
```math
 I'=[6,W-2]\times[14,W-2],\qquad M_G(S)=\sum_{z\in S}(1+|G(z)|)
```
the preceding addition gives, in the same placements of these sets,
```math
 M_G(I')\le C+84M_G(O\setminus I').
```
The length terms cover the count of sites in $I'$. To apply the placement argument take any fixed integer $K_0\ge2\cdot84\cdot4(10+14)$, replace the offsets $(5,13)$ there by $(6,14)$ and take $r=W-K_0-14$. The low-side strips now have widths 10 and 14. Their multiplicities in the centered square are at most $4(10+14)$, whereas each site belongs to at least $K_0$ interiors. Consequently $M_G([-r,r]^2)$ has strictly positive lower exponential rate. The same holds for $F$ by the triangle inequality applied to $G$.

## 5. Sharp rate

Proceed with the averaging of §4 of [FIELD.md](FIELD.md) using $F$. Both signs of the limiting response in §6 there are furnished by the simple down-right paths with two arms. Their completions also have distinct read sites. Thus the vanishing signed average (16) of that note holds unchanged.

For the absolute-mass argument, take the four simple paths with the original arms. To use their horizontal mirrors while keeping both long arms in the same directions as before, add the following fixed detour to each mirror. Reflect the path by $x\mapsto-x$ so it starts at the origin facing west. Start the detour instead at $(-6,6)$ facing east. Travel seven columns to the right by seven pairs, each consisting of a vertical step and an east step. Alternate between heights 6 and 7, starting north. From $(1,7)$ descend seven steps separated by six horizontal steps between columns 1 and 2. From $(1,0)$ step west into the reflected path. Its last read is at $(-2,0)$ with departure south. There are no intersections.

With the detour origin as reference the mirror starts at $(0,0)$ and finishes at $(4,-6)$. Its sites have $x\ge0$ and $y\ge-6$. It therefore admits the disjoint arms and completion of §5 of [FIELD.md](FIELD.md) with $k=4,l=6$. For the original four and separately for the four with the detour, each completed path has the positive-part estimate (12) and the signed limit zero in (14). The absolute-value estimate of §7 there follows for all eight. In the indicated coefficient combinations the arms and the detours cancel. Align the stencil anchors by a fixed translation, permitted by the same change-of-variable argument as (9) applied to the absolute values of the finite stencil sums. The latter involve only finitely many fixed translates of $|F|$, so the errors at the radial cutoff remain negligible. Hence in local coordinates, for every nonnegative continuous $\phi$ supported in the angular neighborhood,
```math
 \frac1{Z_j}\sum_z w_j(z)\phi_z\, |F(z)+F(z+Pe_1)|\ \longrightarrow\ 0 .
```
But (9) of [FIELD.md](FIELD.md) applied to $|F|$ and the reverse triangle inequality show that this expression is at least
```math
 \frac1{Z_j}\sum_z w_j(z)\phi_z
       \big(\exp(\xi(z)\cdot Pe_1)-1\big)|F(z)|+o(1).
```
The first local coordinate was chosen with positive directional derivative at the central direction. Shrink the neighborhood so the factor in parentheses is bounded below by a positive constant. The same finite-cover contradiction now completes the lower bound.

## Reproduction

Run `python -B even_check.py`. This verifies the four words, both stencils, the detour and sample completions with distinct read sites. The recorded output is [even-check.txt](even-check.txt).

