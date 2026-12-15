# Sharp uniform errors in the joint law

Use the square domain, anchor radius and overlapping window counts from [the joint law](../strips/JOINT.md). All budgets $B$ and radii $R$ are nonnegative integers. The set in $J_r(B,R)$ is always nonempty since mask **21EF** at the origin has $N_5=0$. Take integral $r\ge5$. Write
```math
a=\min(B,R/2),\qquad b=\min(B/63,R/20),\qquad T=\min(r,52R),
```
```math
S=\nu_r a+\min(r,104a),\quad
L=g_r b+4\min(r,1040b),\quad O=p(B)T,\quad F=\max(S,L,O).
```
Here $\nu_r,g_r$ are the cyclic counts on $V,G$. The integer $p(B)$ counts the elements of $(199,227,333,522,1419,3823)$ at most $B$.

**Theorem.** The optimal two constants are
```math
\boxed{F-\frac{1114952}{7}\ \le\ J_r(B,R)\ \le\ F+\frac{1500919}{5}.}
```

* Upper equality holds exactly at $B\ge8605$, $R=92$, $100\le r\le242$. The only optimizer is **B2F3** at $(-92,-75)$.
* Lower equality first occurs at $(27227,8644,449462)$ in the coordinatewise order. There $J=2827912$ and $F=20910336/7$. All lower equalities, including ties for $J$, are specified below.

The [companion calculation](LOWER.md) determines the largest possible $F-J$ separately for every length. It includes a segment on which the loss gains 448 every 1152 lengths.

## 1. Every length on the upper side

Put $D^+(r)=\max_{B,R}(J_r(B,R)-F)$. Let $Z$ be the indicated placement, with cost $f=N_5(Z)$ and radius $\rho$.

| Length | Mask | Anchor | $f$ | $\rho$ | $E$ |
|---|---|---|---:|---:|---:|
| $5\ldots16$ | 0CA3 | $(20,-5)$ | 8630 | 20 | 300655 |
| $17\ldots3291$ | B2F3 | $(-92,-75)$ | 8605 | 92 | 320197 |
| $3292\ldots\infty$ | 0CA3 | $(20,-5)$ | 8630 | 20 | 300655 |

Then
```math
D^+(r)=N_r(Z)-g_r\rho/20-4\min(r,52\rho).
```
Every equality has $B\ge f$ and $R=\rho$, and conversely. The optimizer for $J$ is unique at every such pair.

**Reduction.** Since $F$ is nondecreasing in $B,R$, any individual placement gives its largest gap at its own cost and radius. The same reduction applies to retained witnesses in the [joint menu](../joint/solve.py), which preserves the constrained maximum. A positive branch at index $n$ has $N_r-F$ bounded above by its root count for $5\le r\le104$, since its own term in $F$ pays for the cyclic increment at least $n$ times. For $r\ge104$ the upper bound is its root onset. This follows by shortening each growing match to $104kn$ in the [exact formulas](../strips/STRIPS.md). Here $k$ is 1 or 10. The exceptional long residue starts at its certified root in the positive table, leaving its preceding point among the singletons.

For $5\le r\le44$ the [checker](check_remainder.py) evaluates the gap at each retained root, since ordinary counts are constant through 672 by the [root law](../strips/STANDARD.md). At lengths 20 through 44 a root with $E_0<276883$ can be skipped because the winning gap always exceeds 276883. All comparisons are integers after multiplication by 1260. The first change is strict. At 16 the two gaps in the order 0CA3, B2F3 are $257700$ and $257680.8$. At 17 they are $263625$ and $263687.2$.

For $r\ge45$ every positive upper bound is at most 180588. For a retained ordinary ray let $p$ be its number of moving matches and $c=E_0-\sum_i(\ell_i+1)$ the intercept at the root. For $r\le52R$ one has $N_r\le c+pr$. For $r\ge52R$ one has $N_r\le E_0+52p(R-\rho)$. Hence the gap is at most $\max(c,E_0-52p\rho)$. Its maxima over the retained rows for $p=1,\ldots,6$ are
```math
260822,\quad172023,\quad285055,\quad227850,\quad171035,\quad149078.
```
Among the remaining singleton rows other than the two displayed placements, the maximum of $E-2752\min(f/63,\rho/20)$ is 293340. These tests need only the retained rows, since every $J$ has at least one retained or positive witness.

**Two finite profiles.** At either of the displayed radii with $B\ge f$, one has $F=L=g_r\rho/20+4\min(r,52\rho)$. Indeed $g_r>10\nu_r$ and $g_r\rho/20>2\min(r,52\rho)$, by the cyclic counts through 44 and the saturation $g_r=2752$ thereafter. For 0CA3 the gap on $[45,1040]$ is concave with endpoint values 296831 and 293743. It remains 293743 thereafter. This proves the preceding exclusions.

On B2F3 the five largest lengths **plus one** are $3921,2240,951,242,100$. The gap through $r=4784$ for $r\ge45$ is $N_r-4r-63296/5$. By the maximal-match formula its maximum occurs precisely on $[100,242]$, where $N_r-4r=312843$. Comparison of the two profiles on the finite interval $45\ldots4784$ gives the last switch in the table. In particular between 2240 and 3921 the B2F3 gap is $303616.8-3r$, crossing 293743 strictly between 3291 and 3292. Both profiles are constant after 4784.

**Equality and hidden ties.** The winning retained row is unique at each length. Its long term strictly increases if $R$ increases from $\rho$, even at the smallest permitted budget $f$, since $f/63>\rho/20$. Thus the parameter equalities are exact. Any other actual optimizer at these parameters would itself attain the same gap after decreasing $B,R$ to its own cost and radius. It would therefore have radius exactly 20 or 92 as specified and cost at least 8605. These small radii lie entirely in the finite part of the census. The [per-mask five-letter maxima](../../data/windows.csv.gz) leave only the two masks above. The checker forms every active anchor of these masks at the two radii by subtracting a shape cell from a blank-orbit site. The blank orbit is a finite transient and translates of one tile by $(-2,-2)$. The translates can stop as soon as either coordinate of the site is below $-92$. Direct replay of the 206 possible anchors leaves just the two displayed placements above the cost screen, one at each radius. This proves uniqueness even though the menu alone retains only one witness when ties are discarded.

## 2. The lower side

The elementary one-witness estimates in [the joint law, Section 1](../strips/JOINT.md) give $S-J\le62700$ and $O-J\le6\cdot52\cdot148+1$. It remains to control $L-J$. Let $u=\lceil63b\rceil\le B$.

If $u<522$ then $L\le6912\cdot521/63$. If $522\le u<2532$ then $b\le2531/63$. At lengths below 104, $L\le2752b+412$. At larger lengths the four-cycle witness **AD17** of cost 522 is feasible, since $R\ge20b>20\cdot521/63$. Take $n=\lfloor(R-142)/2\rfloor$. By its [four matching lengths](../strips/JOINT.md) and $104n\ge1040b-52\cdot143$,
```math
J\ge4\min(r,1040b)+47118-4\cdot52\cdot143
  =4\min(r,1040b)+17374.
```
Here each root length plus one is below $52\cdot143$. All resulting losses are strictly below $1114952/7$.

For $u\ge2532$ take long residue 4 at
```math
q=\left\lfloor (u-2532)/63\right\rfloor,\qquad
\frac{2531}{63}<b-q\le\frac{2594}{63}.
```
Its cost is at most $u$ and its radius $154+20q$ is below $20b$. At $r<104$ subtracting just its cyclic contribution leaves $L-J\le2752\cdot2594/63+412$. For $r\ge104$ the candidate has onset $125320+6912q$, with four match lengths plus one at most $1040q+6982<1040b$. Its loss from onset is therefore at most $4(1040b-r)_+$, strictly smaller for $r<1040b$. As $L=6912b-4(1040b-r)_+$,
```math
L-J\le6912(b-q)-125320\le1114952/7.
```

### Complete lower equality test

The following conditions are necessary and sufficient. Choose an integer $K\ge432$ and take
```math
B=63K+11,\qquad R\ge20K+4,\qquad r\ge1040K+182.
```
Put $H=6912K-158072$, $n=\lfloor(R-140)/2\rfloor$, $m=\lfloor(R-141)/2\rfloor$. Test the two inequalities
```math
\begin{aligned}
Y&=149078+\sum_{t\in\{1888,3079,3793,4950,4952,6416\}}\min(r,104n+t)\le H,\\
U&=\min(49799+220m,\ 43393+116m+r)\le H .
\end{aligned}
```
At every equality $J=H$, attained on long residue 4 with $q=K-41$. If $Y=H$ add the **597F** endpoint at $n$. If $U=H$ add the short **6E3E** endpoint at $m$. This is the entire optimizer list. Both tests pass strictly at $R=20K+4$ for every permitted $r$.

**Proof.** Equality requires $b-q=2594/63$ and $r\ge1040b$. Thus $63b$ is integral and congruent to 11 modulo 63. This excludes $b=R/20$ for integral $R$. Consequently $b=B/63$, $B=63K+11$ with $K\ge41$, and the radius and length conditions follow by rounding upward. For $41\le K\le60$, use the five-cycle **D9CE** witness at the smallest possible radius. Its index is $10K-71$, and its last saturation corner is at most $6897+104(10K-71)<1040K+182$. Its onset $88399+520(10K-71)$ exceeds $H$ even at $K=60$, where the difference is smallest. For $K\ge61$ the six-cycle **597F** witness is feasible. At the same minimum radius it has index $10K-68$ and is also saturated, giving $6240K+131724$. This exceeds $H$ exactly when $672K<289796$, excluding $K\le431$. Its value at any allowed $R$ is precisely $Y$.

For $K\ge432$ the [28-endpoint theorem](../strips/JOINT.md) applies. Alternatively $T\ge1040K+182$ gives $Y\ge130164+6T>320197+5T$, excluding every singleton and every ordinary family with $p\le5$. Each other long residue has onset at most $6912B/63-1117665/7<H$ from its cost and onset, including the first certified point of residue 7. Every short score is at most $U$ since its radius of entry is at least 141, its onset is at most 49799, and its onset minus initial matching length minus one is at most 43393. Only 6E3E attains either constant. Its actual index is $\min(m,B-976)$. If the budget binds, even at $B-976$ both affine pieces strictly exceed $H$. Thus $U\le H$ is also necessary. At the minimum radius $U\le49799+220(10K-69)<H$.

If $Y=H$, the plateau $149078+6r$ is impossible modulo six. The endpoint is the only maximizing index on that ray. In this case $r>104n+1888$, so $Y\ge149078+6(104n+1888)>49799+220m\ge U$. Hence the two extra ties cannot occur together.

Both types of additional tie occur. At $(B,R,r)=(27857,8868,460012)$, the long and ordinary endpoints tie at 2897032. At $(28991,43235,478603)$, the long and short endpoints tie at 3021448.

For onset the sharp lower loss remains $1114952/7$, while the sharp upper error is 293743. In the lower equality test at onset take $r=\infty$ inside the minima.

## Verification

Run the following from the project root with Python 3.10 or later. The checker reads the joint menu and the original five-letter screen. The coverage, ordinary profiles and positive formulas are inputs as proved in the linked notes. No new global enumeration is needed.

~~~sh
python -B advance/remainder/check_remainder.py
python -B advance/remainder/check_remainder.py --at 27227 8644 449462
~~~
