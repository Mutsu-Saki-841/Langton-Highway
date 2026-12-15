# The exact order of the optimizing placements

In the joint problem of [JOINT.md](JOINT.md), the leading-rate diagram suggests that the same short placement can win twice. The following finite theorem limits the number of changes, including effects of integer budgets and radii. All constants are for the square census and the anchor radius used in that note. The proof starts from Theorem 2 there.

**Theorem.** Fix integers $B,R$ satisfying either $B\ge3823,\ R\ge7221$ or $B\ge8717,\ R\ge1664$. The second range uses the exclusion theorem in [CORNERS.md](CORNERS.md). As the integer length $r$ increases from 104 to infinity, there are at most **five** intervals of strict endpoint leadership. The example $B=630000,\ R=1000000$ in Section 4 of [JOINT.md](JOINT.md) attains this bound. At any length at most two distinct endpoints tie for the maximum.

Here an endpoint is the farthest feasible index on a specified branch. On the ordinary 597F ray the earlier indices on its equal-value plateau must be added to recover all placements. The bound on ties is for endpoints. A plateau can contain many placements of that ray.

There are two alternatives. Write
```math
 q_B=\left\lfloor\frac{B-2532}{63}\right\rfloor,\qquad
 q_R=\left\lfloor\frac{R-154}{20}\right\rfloor .
```

* If $q_B<q_R$, the strict leaders occur in a subsequence of
  $$
  S_i,\quad L_3,\quad L_4,\quad S_i,\quad O .
  $$
  The two occurrences of $S_i$ refer to the very same short placement. The long candidates have mask 4238 at $(j,q)=(3,q_B-1)$ or $(4,q_B)$, and $O$ denotes the 597F endpoint. The lengths at which a long endpoint is at least tied for first form one integer interval, possibly empty or unbounded.
* If $q_B\ge q_R$, every winner is on the long branch. At most three distinct residues take the lead, each occurring in a single interval, with possible isolated ties at the changes. The complete normalized classification is in [long-regimes.csv](long-regimes.csv).

## 1. A single short candidate and the ordinary crossing

Use the same short parameters $e_i,L_i,\rho_i,f_i,n_i$ as in [JOINT.md](JOINT.md). Put $d=2B-R$ and
```math
 C=\max_i\{e_i-L_i-1+116n_i\},\qquad
 n_i=B-\max\{f_i,\lceil(d+\rho_i)/2\rceil\}.
```
The maximizing index $i$ in $C$ is unique. Its mask is given below by the largest lower endpoint at most $d$.

| First $d$ | Mask | First $d$ | Mask | First $d$ | Mask |
|---:|:---:|---:|:---:|---:|:---:|
| $-\infty$ | 453A | 478 | 9602 | 880 | 1176 |
| 434 | 1437 | 516 | 738C | 1019 | E8C1 |
| 442 | 1CE8 | 558 | 639C | 1423 | 7DEF |
| 470 | 9606 | 752 | A3C8 | 1710 | 6E3E |

Indeed, subtract $116B$ from each intercept. These differences are constant for $d\le425=\min_i(2f_i-\rho_i)$. For $d\ge1811=\max_i(2f_i-\rho_i)$ raising $d$ by two decreases all differences by 116. Testing $425\le d\le1812$ therefore covers every integer. The minimum winning margin is three.

Let $O(r)$ be the score of the 597F endpoint at $n_6=\lfloor(R-140)/2\rfloor$. In the following crossing argument assume either the first stated range or $B\ge8717$ and $2134\le R<7221$. The smaller radii in the second range always have $q_B\ge q_R$ and are handled directly in Section 2. Write
```math
 \tau=(C-149078)/5,\qquad h=1888+104n_6,\qquad a=\min(B,R/2).
```
Then $105<\tau<h$. The exact upper envelope of the short candidates and $O$ is
```math
 H(r)=
 \begin{cases}
 C+r,&104\le r\le\tau,\\
 O(r),&r\ge\tau .
 \end{cases} \tag{1}
```
At $\tau$ the two descriptions agree. A tie occurs there whenever $\tau$ is integral and neither is beaten by a long candidate.

To prove (1), observe that $a\ge1067$, $n_i\ge a-976$ and $L_i\ge6389$. Every short saturation length $104n_i+L_i+1$ exceeds $104a-95115$. The short root 6E3E and a common upper bound give
```math
 116a-69823\le C\le116a+49799.
```
For $a\ge3610.5$ the lower bound gives $\tau>105$. In the remaining range $B\ge8717,\ 2134\le R<7221$, the 6E3E index $\lfloor(R-141)/2\rfloor$ is feasible. It gives $C\ge43393+116\cdot996=158929$, also sufficient. The upper bound gives $\tau<104a-95115<h$, using $a\ge1067$ and $h\ge52R-5444\ge104a-5444$. Up to $\tau$ the short scores are all unsaturated. Up to $h$ the ordinary score equals $149078+6r$ except for a loss of one at $r=104$, where the short leader is strictly greater. For $\tau<r\le h$ every short score is at most $C+r<O(r)$. For $r>h$ the ordinary lower bound in [JOINT.md](JOINT.md) gives
```math
 O(r)\ge130164+6\min(r,52R)\ge130164+6(104a-5444)>49799+220a.
```
The right side bounds every short onset. This proves that only the indicated short index can ever be a global leader.

When $d\le1811$, the short root 6E3E can use index $B-976$. Its score is
```math
 \min(220B-164921,\ 116B+r-69823).
```
Both expressions exceed $(6912B-9606024)/63$, the common upper bound on long onsets from [STRIPS.md](STRIPS.md). Thus there is no long winner in this range of $d$. For $d>1811$ the short candidate has mask 6E3E and
```math
 C=43393+116\left\lfloor(R-141)/2\right\rfloor . \tag{2}
```
In particular $C$ is odd and $C\equiv1\pmod4$.

## 2. A sufficient condition for long dominance

Set $q=\min(q_B,q_R)$ and $T=\min(r,52R)$. In the first range $R\ge7221$, if $q\ge R/20-12$, the long residue 4 at this index already strictly exceeds all short and ordinary candidates at every $r\ge104$. Indeed
```math
 \begin{aligned}
 L_4(r)&\ge99864+2752q+4\min(r,1040q)\\
 &\ge(2752/20)R+4T+16920 .
 \end{aligned}
```
This exceeds $49799+110R$ and $174156+6T$ for $R\ge7221$, since $T\le52R$. These last expressions bound the short and ordinary competitors. In particular, $q_B\ge q_R$ implies this sufficient condition, because $q_R\ge(R-173)/20$. If the condition fails, then
```math
 M=1040q+6982<h,
```
as $h\ge52R-5444$ and $5444+6982<12\cdot1040$. Here $M$ is the last saturation corner of residue 4.

**Extension to the second range.** For $B\ge8717,\ 1664\le R\le2113$ one has $q_B\ge q_R$. For each of these 450 radii, take the feasible long endpoints at budget 8717. At least one such candidate $j$, with onset $E_j$ and last saturation corner $M_j$, satisfies all three inequalities
```math
 N_{104}(j)>49799+110R,\qquad E_j>149078+6M_j,\qquad E_j>174156+624n_6 .
```
The minimum over radii of the largest available minimum margin is 2270. This finite check uses just the ten endpoint formulas. Since a long score has slope at most five, the middle comparison gives strict leadership over $O$ through $M_j$. The last comparison handles every later length. The first comparison excludes all short placements.

For $B\ge8717,\ R\ge2114$ one has $q\ge98$. The last corner $M=1040q+6982$ gives
```math
 125320+6912q-(149078+6M)=672q-65650\ge206.
```
Thus the long score strictly exceeds $O$ at least until $M$. When $q_B\ge q_R$ we can use $q=q_R\ge(R-173)/20$ to verify both remaining comparisons
```math
 125320+6912q>174156+312(R-140),\qquad
 99864+2752q+416>49799+110R.
```
Both hold at 2114 and their margins increase. This completes long dominance for the entire radius-limited case.

## 3. Long scores when $q_B<q_R$

Now $q=q_B\ge20$ and every long residue is limited by the budget. For $\lambda=B\bmod63$ put
```math
 k_j=\left\lceil(f'_j-\lambda)/63\right\rceil-
      \left\lceil(2532-\lambda)/63\right\rceil.
```
For all $j\ne4$ these integers satisfy $k_j\ge1$, so that whenever $q-k_j\ge0$ the anchor of residue $j$ at this index obeys $146+2j+20(q-k_j)\le154+20q\le R$. Negative indices are omitted.

Put $z=r-1040q$ and let $A=\{5229,5989,6005,6565\}$. After subtracting $6912q$ the long score for $j$ is at most
```math
 P_j(z)=e'_j-6912k_j-\sum_{a_i\in A}(a_i+1+104j-1040k_j-z)_+ .
```
This drops only the optional extra loss at $j=2$. Every corresponding corner of $P_j$, $j\ne4$, occurs earlier than the corner of $P_4$. Thus $P_4-P_j$ is nondecreasing. Its value at sufficiently negative $z$ is
```math
 125320-e'_j+2752k_j+416(j-4).
```
The minima over the 63 residues of $B$ in index order $0,\ldots,9$ are
```math
 3284,\ 1343,\ 2413,\ -1120,\ 0,\ 1384,\ 2136,\ 4776,\ 1772,\ 10108 .
```
Only $j=3$ might compete. When $12\le\lambda\le53$, $k_3=2$ and the gap is 1632. Otherwise $k_3=1$ and the gap is $-1120$.

In the latter case the two actual functions have constants and corners

| Candidate | Constant after subtracting $6912q$ | Four corners in $z$ |
|---|---:|---|
| $L_3$ | 121864 | 4502, 5262, 5278, 5838 |
| $L_4$ | 125320 | 5646, 6406, 6422, 6982 |

On $5278\le z\le5646$, $P_3-P_4=16162-3z$. This changes sign strictly between 5387 and 5388. The preceding monotonicity proves that the long leader is exactly $L_3$ through $r=1040q+5387$ and exactly $L_4$ thereafter. There is no integer tie. In the other budget residues $L_4$ leads throughout.

Let $L(r)$ denote this optimal long score, extended piecewise linearly to real lengths by the maximum of the displayed functions. Every slope is between 1 and 4 until $M=1040q+6982$, and zero thereafter. At the possible transition the old slope is 1 and the new slope is 4. This upward change is why an argument assuming concavity of the whole upper envelope would be inadequate.


## 4. Exactly one possible return

Assume first $q_B<q_R$. In the first range, Sections 1 and 2 already deal with $d\le1811$ and $q\ge R/20-12$. Otherwise (2) holds and $M<h$. The following argument also works in the second range whenever $M<h$. On $[104,\min(M,\tau)]$, the difference
```math
 D(r)=L(r)-H(r)
```
is nondecreasing. After $\min(M,\tau)$ it is nonincreasing. Indeed, if $M$ is first then $L$ has become constant while $H$ continues to increase. If $\tau$ is first then $H$ has slope 6 up to $h$ while $L$ has slope at most 4. After $h$, $L$ is constant and $O$ is nondecreasing. The strict and weak superlevel sets $D>0$ and $D\ge0$ are therefore intervals, also upon restriction to integers.

In the remaining part of the second range $M\ge h$, the inequality $q\ge98$ gives $L>O$ through $M$. Here $D$ is nondecreasing up to $\tau$, strictly positive from $\tau$ through $M$, and nonincreasing after $M$. Its two superlevel sets are intervals in this case as well.

The only flat pieces before the peak come from a single active loss in $L$ against a short score of slope 1. On each such piece the intercept of $L$ is even while $C$ in (2) is odd. Thus no flat piece consists of ties. At the other end, equality of the two saturated values would require
```math
 125320+6912q=174156+624n_6,
```
which fails modulo 48. The final plateau has no ties either. The long score can tie the baseline only at the ends of its interval.

**No triple tie.** In the remaining case a triple tie would require integer $r=\tau$. From (2) and $5r=C-149078$ this forces $r\equiv3\pmod4$, so $149078+6r\equiv0\pmod8$. Both constants for the long candidates, including $6912q$, are divisible by 8. Each of their corners, including $1040q$, is congruent to 6 modulo 8. All active losses are therefore congruent to one common odd number modulo 8. A sum of one, two, three or four such losses cannot vanish modulo 8. With no active losses, either long onset is 1 modulo 3 while $149078+6r$ is 2 modulo 3. All possibilities are excluded.

Together, these facts prove the stated sequence of strict leaders. Outside the long interval the baseline changes at most once, from $S_i$ to $O$. Inside that interval the only possible change is from $L_3$ to $L_4$. A possible isolated equality at an end of the long interval is kept as a tie. If there is no strict long leader, an isolated equality cannot split a single strict baseline interval into two. A real maximum at $M$ cannot be zero by the parity of $C$ and the even corner $M$, and a maximum at $\tau$ either lies between integers or is covered by the triple-tie exclusion. In the former case any isolated integer equality without a strictly positive integer value can occur only at one or both of the two integers adjacent to $\tau$. This completes the proof for $q_B<q_R$.

## 5. The 320 radius classes when $q_B\ge q_R$

Section 2 proves strict long dominance. It remains to order the ten possible long endpoints. Write
```math
 B=63b+\lambda,\quad R=20v+\eta,\quad \Delta=b-v,\qquad
 0\le\lambda<63,\quad0\le\eta<20.
```
For $0\le j<10$ let
```math
 a_j=\left\lceil(f'_j-\lambda)/63\right\rceil,\qquad
 c_j=\left\lceil(146+2j-\eta)/20\right\rceil,\qquad
 w_j=\max(a_j,\Delta+c_j).
```
The endpoint indices satisfy
```math
 q_j=b-w_j=Q-u_j,\qquad Q=b-\min_i w_i,\qquad u_j=w_j-\min_i w_i .
```
The condition on residue 4 is $\Delta\ge a_4-c_4$. This lower endpoint is between 32 and 34. Once $\Delta\ge57$, $w_j=\Delta+c_j$ for every $j$, since $a_j\le64$ and $c_j\ge7$. Hence the finite enumeration over $\lambda,\eta$ and $a_4-c_4\le\Delta\le57$ covers the entire parameter range, with repetitions. It produces exactly 320 distinct offset vectors $(u_0,\ldots,u_9)$, all entries between 0 and 24. Each class occurs for arbitrarily large $B,R$ by raising $b,v$ together.

For each vector it suffices to test $Q=75$. In an actual instance $Q\ge q_R\ge75$. To pass from 75 to $75+K$, $K\ge0$, consider the correction $(242-r)_+$ for $j=2$ separately. Through $r=241$ all the growing losses are active and all scores gain $2752K$. At $242\le r\le242+1040K$ the fixed correction has vanished and every growing loss is still active, so the identity of the leader is the one at 242 in the original profile. For $r\ge242+1040K$ the scores are exactly the original scores at $r-1040K$ plus $6912K$. In every class the initial leader is unique and remains the same through 242. This proves the reduction for all lengths.

For the 320 test cases the exact intersection algorithm in [JOINT.md](JOINT.md) gives the following counts.

| Number of distinct leaders | Number of isolated ties | Classes |
|---:|---:|---:|
|1|0|146|
|2|0|31|
|2|1|107|
|3|1|10|
|3|2|26|

The checker verifies that all tie rows are single integers with precisely the two adjacent winners present and that each winning residue occurs just once after deleting ties. This gives at most three strict intervals here, completing the theorem.

### Reading the data

In [long-regimes.csv](long-regimes.csv) select the rows for the normalized offsets $u_0,\ldots,u_9$. The three sample columns give one choice of $\lambda,\eta,\Delta$ realizing those offsets. The last three columns give the inclusive lower and upper endpoints in $z=r-1040Q$ and the winning residue or tied pair. A blank lower endpoint covers all earlier allowed lengths down to 104, and a blank upper endpoint covers all later lengths. For each selected residue the maximizing index is $q_j=Q-u_j$.

Run the following in this directory after the checks in [JOINT.md](JOINT.md).

~~~sh
python -B check_switches.py
~~~

The optional flag --write regenerates the CSV. The numerical part uses only integer or rational comparisons and the already proved root parameters. It verifies the short staircase, the budget residues, all arithmetic bounds and the complete radius partition. It does not rerun the trajectory or coverage certificates.

