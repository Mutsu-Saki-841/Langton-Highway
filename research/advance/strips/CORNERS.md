# Sharp simultaneous budget and radius cutoffs

Use $J_r(B,R)$ and the list of at most 28 endpoints in [JOINT.md](JOINT.md). The list includes the farthest feasible index from each of the 17 short and ten long families and from the ordinary 597F ray. It omits infeasible roots and uses the first isolated long residue-7 placement as index zero. For complete optimizer recovery include the earlier ordinary indices tied with its endpoint, exactly as specified in that note. No other placements are added.

For a lower pair $(B_0,R_0)$ ask whether this rule works for **all** feasible $B\ge B_0$, $R\ge R_0$ and all indicated window lengths. The two versions ask for the correct maximum value alone, or for the value and every maximizing placement.

**Theorem.** The table lists every coordinatewise minimal pair. A lower pair works if and only if it is at least one listed pair in both coordinates.

| Window lengths | Output required | Minimal pairs $(B_0,R_0)$ |
|---|---|---|
| $r\ge6$ | Value | $(3823,8885)$, $(8717,1664)$ |
| $r\ge6$ | All optimizers | $(3823,8887)$, $(8717,1664)$ |
| $r\ge5$ | Value | $(3823,15449)$, $(8631,8885)$, $(8717,1664)$ |
| $r\ge5$ | All optimizers | $(8631,8887)$, $(8717,1664)$ |

This sharpness concerns the specified endpoint rule. For a different rule allowing additional finite competitors, the cutoffs may change.

## Low-budget rectangles for $r\ge6$

For $B\ge3823$ and $R\ge8885$, Theorem 2 of [JOINT.md](JOINT.md) already gives complete recovery through the entire range $r\ge11$. It remains to handle lengths 6 through 10.

The [five-window budget reduction](../budget/README.md) stores the co-winners at each exact cost on the finite and ordinary part, with ordinary counts constant at these lengths. Over its 27,032 representatives of cost unrestricted or at most 5348 we read off the following upper bounds. Including the 27 positive roots in the aggregation preserves the bounds for the remaining cases. The inactive orbit is smaller still.

| Cases or witness | $N_6$ | $N_7$ | $N_8$ | $N_9$ | $N_{10}$ |
|---|---:|---:|---:|---:|---:|
| Cost through 5348 | 21826 | 42522 | 69122 | 91844 | 109665 |
| Unrestricted cost | 34715 | 67408 | 109416 | 145469 | 173750 |
| Short 453A, $n=3538$ | 26175 | 59497 | 89544 | 133787 | 174218 |
| Short 6E3E, $n=4372$ | 34715 | 77985 | 117828 | 174761 | 226462 |
| Short 6E3E, $n=4373$ | 34722 | 78001 | 117852 | 174797 | 226509 |

At $3823\le B\le5348$ the 453A witness costs 3823, has radius 7221, and strictly beats the first row. At $B\ge5349$ the 6E3E witness at index 4372 costs 5348 and has radius 8885. It meets or beats every entry of the second row and gives the claimed value bound. Raising the index to 4373 costs 5349, has radius 8887 and makes every comparison strict. The ordinary six-cycle score is included in the endpoint rule, and all positive scores increase strictly in their own indices.

The only possible extra finite equality for these five lengths at $R\ge8885$ is $N_6=34715$. The budget table records one finite witness for that unrestricted six-letter maximum, mask B2F3 at $(-92,-75)$ of cost 8605. When this score is the maximum and $B\ge8605$, the query program identifies the extra finite tie separately.

## High-budget rectangle for all $r\ge5$

If $B\ge8717$ and $R\ge1664$, the long candidate $j=9,q=75$ is always feasible. Its five-letter count is 8717. For $5\le r\le21$ its scores strictly exceed the previous [finite and ordinary maxima](../../SHARP.md). For $22\le r\le103$ its score is at least $N_{22}=324017$ while the omitted cases are bounded by
```math
 \max_{0\le p\le5}\{U_p+p(1456+103)\}=320197.
```
Here the $U_p$ are the ordinary and finite upper bounds from [SIX.md](SIX.md).

For $104\le r\le72588$ the long witness has count $359452+4r$ since all four growing losses are still active. This strictly exceeds $U_p+p(1456+r)$ for $0\le p\le5$, as checked at the two endpoints of the interval. For $r>72588$ we have $T=\min(r,52R)>72588$, since $52\cdot1664=86528$. The ordinary 597F endpoint now contributes at least $130164+6T$, strictly above $U_p+p(1456+T)$ for each remaining $p$. This is the same radius estimate as in [JOINT.md](JOINT.md), independent of the higher radius threshold used there. Thus all omitted placements are strictly excluded at every length.

## The extra five-letter conditions

At $R\ge15449$ the short root 6E3E can realize every five-letter cost from 976 through 8630 by increasing its index one at a time. Thus for $3823\le B\le8630$ the endpoint rule gives $J_5=B$. In fact, for $285\le B<976$ the 453A root fills the remaining costs at these radii.

For $B\ge8631$ and $R\ge1930$ the long candidate $j=2,q=89$ is feasible and has $N_5=8631$, strictly above every finite and ordinary cost. This covers both low-radius pairs with budget threshold 8631 listed in the theorem. The high-budget rectangle was already proved directly. These observations finish sufficiency.

## Boundary obstructions

We check the obstructions in descending order of the size of the regions they rule out.

* **Minimum budget.** At $B=3822$ the 597F ray is infeasible. Every positive index is bounded at this fixed budget, so every listed score is bounded independently of $R$ and $r$. The five-cycle ordinary witness D9CE of cost 1419 has unbounded onset $88399+520n$. For each $n$ choose the radius to include it and the window length at least its onset plus 20. At that length it attains its onset by the maximal-match formula. The rule fails for arbitrarily large radii.
* **Minimum radius.** At $R=1663$ the unrestricted endpoint maximum at $r=6$ is 34714, attained by $j=9,q=74$. The omitted placement B2F3 at $(-92,-75)$ has cost 8605 and $N_6=34715$. This obstruction persists at arbitrarily high budgets.
* **The last budget before 8717.** At $B=8716,R=8884$ the endpoint maximum at $r=6$ is still 34714. The same finite competitor wins. At $B=8716,R=8886$ the short candidate 6E3E reaches 34715, yet the finite competitor remains tied. These two tests force the respective lower radii 8885 and 8887 whenever $B_0\le8716$.
* **The last budget before 8631.** At $B=8630,R=15448$ the largest endpoint cost is 8629. Mask 0CA3 at $(20,-5)$ has cost exactly 8630. This forces the radius 15449 for values if $r=5$ is included and $B_0\le8630$. For that same budget the finite placement continues to maximize $N_5$ at every larger radius, so the endpoint rule alone cannot list every optimizer for any $B_0\le8630$.

Combining the necessary inequalities with the sufficient rectangles proves that every listed pair is minimal and that the table is complete.

## Reproduction

Run the prerequisites in [JOINT.md](JOINT.md), including the synchronized tables if the ordinary minimum costs are to be rechecked. Then run

~~~sh
python -B check_corners.py
~~~

The script aggregates the cost caps from ../budget/data/representatives.csv.gz, independently replays the two finite obstructions with their infinite-tail certificates, reconstructs all endpoint values from the root formulas and checks the full set of dominance inequalities. The input path is overridable with --reps. The completeness of the aggregate caps depends on the finite budget census and the ordinary constant-increment certification.

