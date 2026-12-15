# A joint budget, radius and window law

We place a nonempty black set in a translated $4\times4$ square. The lower-left corner $b$ of the tight bounding box is the anchor, with $\|b\|_\infty\le R$. Use the conventions and cyclic words of [STRIPS.md](STRIPS.md). We count all overlapping defective starts $N_r$. For nonnegative integral $B,R$ define
```math
 J_r(B,R)=\max\{N_r(X):N_5(X)\le B,\ \|b(X)\|_\infty\le R\}
```
whenever this set is nonempty. The restriction to feasible pairs matters when the budget is very small. For $r\le4$ all counts vanish because $W^\infty$ contains every four-letter binary word.

We use the square coverage and ordinary-cycle certificates from the original census. The positive families are the 17 short branches with increment word $V$ and the ten residues of the long branch with increment word $G$. Their exact formulas appear in (3) and (4) of [STRIPS.md](STRIPS.md). Ordinary branches carry only standard cycles. Write $p$ for their number of **pre-onset** cycles and $U_p$ for the largest root onset at given $p$. Individual cases have onset at most $U_0=320197$. The bounds and the six-cycle branch are checked in [SIX.md](SIX.md).

## 1. Uniform approximation, including small budgets

Let $\nu_r=d_r(V)$ and $g_r=d_r(G)$ count the missing windows in a cyclic turn. Then $\nu_5=1$, $g_5=63$, $\nu_r=116$ for $r\ge25$ and $g_r=2752$ for $r\ge45$. Put
```math
 a=\min(B,R/2),\qquad b_*=\min(B/63,R/20),\qquad T=\min(r,52R).
```
For each $p\in\{1,\ldots,6\}$, write $m_p$ for the smallest five-letter cost of an ordinary branch with that $p$. The values are
```math
 (m_1,\ldots,m_6)=(199,227,333,522,1419,3823),\qquad
 p(B)=\max\bigl(\{0\}\cup\{p:m_p\le B\}\bigr).
```
Define
```math
 F=\max\bigl\{\nu_r a+\min(r,104a),\
 g_r b_*+4\min(r,1040b_*),\
 p(B)T\bigr\}. \tag{1}
```

**Theorem 1.** For every feasible pair $(B,R)$ and every integer $r\ge5$,
```math
 F-290304\ \le\ J_r(B,R)\ \le\ F+320197 . \tag{2}
```
The constants are convenient estimates. No assertion of optimality is made. The formula is uniform even when $B/R\to0$, when $r<20$, and when the radius is smaller than every selected branch root.

### Data needed at small budgets

The following minimum witnesses have the indicated masks and base anchors. Each branch advances by $n(-2,-2)$, $n\ge0$. The columns give the onset $e$, lower cut $c$, crossing count per cut, and constants $A_p$ for the growing matches.

| $p$ | $m_p$ | Roots at minimum | Mask | Anchor | $e$ | $c$ | Crossings | $A_p$ |
|---:|---:|---:|:---:|:---:|---:|---:|---:|:---|
|1|199|9713|0001|$(-137,-119)$|16446|22|31|6433|
|2|227|1|EF6C|$(-147,-117)$|24099|22|50|6348, 6566|
|3|333|1|B14E|$(-140,-122)$|36726|22|81|6208, 6405, 6585|
|4|522|1|AD17|$(-142,-123)$|47118|50|100|5350, 5380, 6065, 6416|
|5|1419|1|D9CE|$(-146,-117)$|88399|27|127|4860, 5459, 6104, 6476, 6896|
|6|3823|1|597F|$(-140,-123)$|174156|80|158|1887, 3078, 3792, 4949, 4951, 6415|

The minimum columns come from a streaming join, in square-branch order, of the original 1,832,969 branch records with the independent five-letter counts. Removing the 27 exceptional records leaves 1,832,942 ordinary roots. Their costs remain constant along each ray by the recorded histories and the standard-cycle increment theorem. The minimum is over ordinary roots of a specified type, and may exceed a finite placement's cost.

For each selected witness, the finite verifier replays indices $n=0,\ldots,7$. It checks the full future-ray certificate, the crossing logs, the strip mass $104p$, signed unit winding, the normalized copies, the entries and chronologically ordered core events. For odd $p$ the permanent orbit stays on the high side of the strip, for even $p$ on the low side. The largest lifted span is two for $p\le4$ and three for $p=5,6$. At $n=6$ at least four periods are present in each core. The cores belong to distinct maximal matching intervals, as checked at every tested index with all cores present. The arbitrary-span fixed-gap lemma and interior insertion proof in [STRIPS.md](STRIPS.md) now extend the observations to every $n$. For lengths at least 104 the complete list of finite maximal matches has lengths $a_i+104n$ for $a_i\in A_p$, together with a single additional 104 when $p=6$. Consequently
```math
 N_r=e-\sum_{a_i\in A_p}(a_i+1)
 +\sum_{a_i\in A_p}\min(r,104n+a_i+1)
 -\mathbf1_{\{p=6\}}(105-r)_+,\qquad r\ge104 . \tag{3}
```
For $p=6$ the verifier also checks constancy at lengths 5 through 104, again extended by insertion. Individual ordinary branches with several cores need not be assumed to have this particular match structure. The lower bound uses only the six displayed witnesses.

### Proof of Theorem 1

An ordinary competitor satisfies $p\le p(B)$. From the contiguous cores and the span bound $D\le14$ in [SIX.md](SIX.md),
```math
 N_r\le U_p+p(1456+r),\qquad N_r\le E\le U_p+52pR .
```
Together these imply $N_r\le U_p+1456p+pT$. The largest $U_p+1456p$ over $0\le p\le6$ is 320197, which also covers every individual case.

A feasible short index satisfies $n\le a$. For $r\ge104$ its exact count is
```math
 e_i+116n+\min(104n,r-L_i-1)\le e_i+116a+\min(104a,r).
```
For $5\le r<104$ use $P_i(r)+\nu_r n\le e_i+\nu_r a$. In both cases $e_i\le49799$. Similarly a feasible long index satisfies $q\le b_*$. Its count for $r\ge104$ is bounded by $e'_j+2752b_*+4\min(1040b_*,r)$ upon dropping the optional extra loss at $j=2$ and shortening the four matches to $1040q$. For smaller $r$ use $I_j(r)+g_r q\le e'_j+g_r b_*$. Here $e'_j\le180588$. This gives the upper bound in (2), including the first isolated placement at $j=7$.

For the lower bound take one witness for each term of (1). If a selected root is infeasible we will show its target term is bounded by the stated error, so nonnegativity on any feasible pair suffices.

* The short witness is mask 453A with $n=\min(B-285,\lfloor(R-145)/2\rfloor)$. When $n\ge0$, one has $a-n\le285$. For $r\ge104$ the constant $e_i-L_i-1$ is positive, so its count is at least $116n+\min(r,104n)$. The loss is at most $220\cdot285$. For shorter windows the loss is at most $116\cdot285+104$. When $n<0$, one has $a<285$ and the short term is at most $220\cdot285$.
* The long witness is residue 4 with $q=\min(\lfloor(B-2532)/63\rfloor,\lfloor(R-154)/20\rfloor)$. For $q\ge0$ we have $b_*-q<42$. The constant $e'_4-\sum_{a_i\in\{5229,5989,6005,6565\}}(a_i+416+1)$ is positive. Thus for $r\ge104$ the witness gives at least $2752q+4\min(r,1040q)$, losing at most $6912\cdot42=290304$. For shorter windows the loss is at most $2752\cdot42+416$. If $q<0$, then $b_*<42$ suffices.
* When $p=p(B)>0$, let $\rho\le147$ be the selected ordinary witness's root radius. If $R\ge\rho$, take $n=\lfloor(R-\rho)/2\rfloor$. For $r\ge104$ equation (3) has positive constant before the minima and $104n\ge52R-52(\rho+1)$. The loss from $pT$ is at most $p\cdot52(\rho+1)+1$. If $R<\rho$, then $pT\le6\cdot52\cdot147$. At $r<104$ use simply $pT\le624$. When $p(B)=0$ the target is already zero.

Each loss is at most 290304. Taking the largest target proves (2).


## 2. Scaling diagram and all boundary cases

Let $R\to\infty$ over feasible pairs, $B/R\to x$ and $r/R\to y$ with $x,y\in[0,\infty]$. First suppose $r\to\infty$ and $x>0$. Write $a_x=\min(x,1/2)$ and $b_x=\min(x/63,1/20)$. Dividing (2) by $R$ gives
```math
 \lim J_r(B,R)/R=\max\{S,L,O\}, \qquad
 \begin{cases}
 S=116a_x+\min(y,104a_x),\\
 L=2752b_x+4\min(y,1040b_x),\\
 O=6\min(y,52).
 \end{cases} \tag{4}
```
The three labels refer to short, long and ordinary. Strict leading-rate dominance forces the winning family eventually. A leading-rate tie does not in itself force a finite tie.

For the full diagram put
```math
 x_1=\frac{1827}{2936},\quad x_2=\frac{203}{320},\quad
 x_3=\frac{1827}{1376},\quad x_4=\frac{91}{32},\quad x_5=\frac{63}{20}
```
and
```math
 \alpha=\frac{58-2752x/63}{3},\quad
 \beta=\frac{6912x}{63}-58,\quad
 \gamma=\frac{58}{5},\quad \delta=\frac{128x}{7}.
```
The table lists the maximizing labels as $y$ increases from zero to infinity. Each arrow at the displayed value means that both adjacent labels tie at that value, except where the table explicitly adds a third label. Braces mean the entire displayed set of ties.

| Range of $x$ | Leaders in order of increasing $y$ |
|---|---|
| $0<x\le1/2$ | $S\xrightarrow{116x/5}O$ |
| $1/2<x<x_1$ | $S\xrightarrow{\gamma}O$ |
| $x=x_1$ | $S\xrightarrow{\gamma}O$, with a separate tie $\{S,L\}$ at $y=\alpha=\beta<\gamma$ |
| $x_1<x<x_2$ | $S\xrightarrow{\alpha}L\xrightarrow{\beta}S\xrightarrow{\gamma}O$ |
| $x=x_2$ | $S\xrightarrow{\alpha}L\xrightarrow{\gamma}O$, with $\{S,L,O\}$ at $y=\gamma=\beta=\delta$ |
| $x_2<x<x_3$ | $S\xrightarrow{\alpha}L\xrightarrow{\delta}O$ |
| $x=x_3$ | $\{S,L\}$ at $y=0$, then $L\xrightarrow{\delta}O$ for $y>0$ |
| $x_3<x<x_4$ | $L\xrightarrow{\delta}O$ |
| $x=x_4$ | $L$ for $y<52$, then $\{L,O\}$ for every $y\ge52$ |
| $x_4<x<x_5$ | $L$ throughout |
| $x_5\le x\le\infty$ | $L$ throughout, with the radius cap active on the long family |

Here $x=1/2$ is the short radius boundary and $x=x_5$ is the long radius boundary. The return to the short family for $x_1<x<x_2$ occupies a genuine open region.

**Proof of the diagram.** For $0<x\le1/2$ the full long onset rate is at most $6912x/63<116x\le S$. The short and ordinary lines meet before either saturates at $y=116x/5$. Past that crossing the ordinary rate remains larger. For $x\ge1/2$ set
```math
 z=\min(y,52),\qquad t=\min(1040x/63,52).
```
Now $S=58+z$, $O=6z$ and $L=(172/65)t+4\min(z,t)$. The baseline $\max(S,O)$ changes at $z=\gamma$. Relative to $S$, the difference $L-S$ first increases with slope 3 until $z=t$, then decreases with slope $-1$. Relative to $O$, the difference $L-O$ decreases, with slope $-2$ and then $-6$. It is still positive at $z=t$ since $172/65>2$.

For $x<x_5$ the maximum of $L-S$ is $5872x/63-58$, zero at $x=x_1$. At that point $t<\gamma$. The two crossings with $S$ are at $\alpha,\beta$ whenever they lie on the respective affine pieces. The crossing of $L$ with $O$ is at $\delta$ when $\delta\le52$. The equality $\beta=\gamma=\delta$ first occurs at $x=x_2$ where $t<\gamma$. For larger $x$, $L(\gamma)>O(\gamma)$ by strict increase in $x$ up to $x_5$. Thus $S$ cannot return above the upper envelope after the first $S,L$ crossing. The first crossing reaches zero at $x=x_3$ and disappears for $x>x_3$. The last crossing reaches 52 at $x=x_4$ and then disappears. Clipping $y$ to $z$ explains the half-line of ties at $x_4$. When $x\ge x_5$, $L$ is fixed at its $x_5$ profile and already dominates both other rates.

**Zero budget ratio.** For $x=0$ the short and long terms in (1) are $o(R)$, even for unbounded $r/R$. The exact statement is
```math
 J_r(B,R)/R=p(B)\min(r/R,52)+o(1).
```
At $y=0$ all rates vanish. If $y>0$ the leading value is fixed along every subsequence of constant $p(B)$, and a limit need not exist when $p(B)$ oscillates. If $B$ tends to infinity sublinearly then $p(B)=6$ eventually. If $p(B)=0$ the leading value is zero. These conclusions also cover bounded $r$.

**Bounded windows.** At fixed $r\ge6$ the limiting rate for every $x$ is $\max(\nu_r a_x,g_r b_x)$. For $x>0$, short leads up to
```math
 x_r^*=\frac{63\nu_r}{2g_r}\in(1/2,63/20),
```
where both tie, and long leads thereafter. This uses $10\nu_r<g_r<63\nu_r$ for $6\le r\le104$ from the finite cyclic counts and the saturated increments thereafter. At $r=5$ the rate is $\min(x,63/20)$. Both positive families share this rate for $x\le1/2$. The long family leads strictly for $x>1/2$. Any bounded oscillation in the window lengths is handled by the respective subsequences. When $r\to\infty$ with $r/R\to0$ the boundary is $x_3$, agreeing with (4).


## 3. Exact maximum from at most 28 placements

The uniform approximation has a complementary finite form. The bounds here follow from the original census. The later [CORNERS.md](CORNERS.md) gives the sharp simultaneous cutoffs using the additional small-window budget table. The [order theorem](SWITCHES.md) bounds how often the winning endpoint can change. For each short root $i$, with radius $\rho_i$ and cost $f_i$, and for each long residue $j$, with first cost $f'_j$, take
```math
 n_i=\min\{B-f_i,\lfloor(R-\rho_i)/2\rfloor\},\qquad
 q_j=\min\{\lfloor(B-f'_j)/63\rfloor,\lfloor(R-146-2j)/20\rfloor\}.
```
Drop negative indices. The long costs are $(3060,2599,3024,2637,2532,2998,2861,3183,2873,3992)$. Evaluate (3) and (4) of [STRIPS.md](STRIPS.md) at these endpoints. Include the six-cycle candidate of [SIX.md](SIX.md) at
```math
 n_6=\lfloor(R-140)/2\rfloor
```
when $B\ge3823$ and $n_6\ge0$. The subscript 6 here denotes the ordinary ray, separately from the short indices.

**Theorem 2.** The maximum of this list equals $J_r(B,R)$ in each of the following ranges.

| Window | Sufficient budget | Sufficient radius |
|---|---:|---:|
| $r\ge11$ | $B\ge3823$ | $R\ge7221$ |
| $6\le r\le10$ | $B\ge5044$ | $R\ge9663$ |
| $r=5$ | $B\ge976$ | $R\ge15451$ |

For $r\ge6$ the complete optimizer list is obtained from the tied endpoints. On the six-cycle ray, if its endpoint is tied for first, also include all indices
```math
 \min\bigl(n_6,\max(0,\lceil(r-1888)/104\rceil)\bigr)\ \le\ n\le n_6.
```
For $r=5$, if the winning score exceeds 8630 only the positive endpoints attain it. Otherwise additional finite and ordinary optimizers may occur.

### Proof

On each positive branch, $N_r$ increases strictly in its index even across a corner of the large-window expression. Each long increment is at least $6912-4\cdot1040=2752$ at $r\ge104$ and each short increment is at least $220-104=116$. The increments at shorter lengths are the positive cyclic counts. The six-cycle formula is nondecreasing, strictly increasing until it reaches the plateau. The lower bound on the optimizing indices follows from the smallest growing match length $1887+104n$.

For lengths 6 through 21, the prior [finite maxima and screened maxima](../../SHARP.md) bound every case outside the positive rays. The upper bounds for increasing $r$ are
```math
 \begin{gathered}
 34715,\ 67408,\ 109416,\ 145469,\ 173750,\\
 196778,\ 216939,\ 234978,\ 248580,\ 259451,\ 267644,\\
 273958,\ 279510,\ 284069,\ 287815,\ 291063.
 \end{gathered}
```
The short placement $X_{5044}$ of mask 453A has radius 9663 and beats the first five bounds. The placement $X_{3823}$ has radius 7221 and beats the last eleven. For $22\le r\le104$, $X_{3823}$ beats even $320197+6(1456+r)$. The verifier checks these finite inequalities.

For $r\ge104$ write again $T=\min(r,52R)$. If $T\le72588$, then $T=r$ under the stated radius bound. The six-cycle endpoint reaches its full unconstrained plateau because
```math
 1888+104\lfloor(7221-140)/2\rfloor>72588.
```
Together with $X_{3823}$ it strictly excludes every finite and remaining ordinary case by the crossing inequalities at $B=3823$ proved in [SIX.md](SIX.md). At $r=104$ the one-unit correction of the six-cycle candidate is harmless, as $X_{3823}$ already excludes those competitors.

If $T>72588$, then $104n_6\ge52R-7332$. Using $A_6$ from (3), the six-cycle endpoint has
```math
 N_r\ge 149078+6T-\sum_{a_i\in A_6}(7332-a_i-1)=130164+6T .
```
Indeed every $a_i+1<7332$. For each $0\le p\le5$, the remaining cases have the upper bound $U_p+1456p+pT$, and
```math
 \max_{0\le p\le5}\frac{U_p+1456p-130164}{6-p}=72588 .
```
This again gives strict exclusion. The separation into $T\le72588$ and $T>72588$ avoids any assumption that an arbitrarily remote point is allowed under the radius constraint.

For $r=5$ every finite or ordinary case has $N_5\le8630$ by the original finite maximum. The short branch 6E3E has root radius 141 and cost 976. At $R=15451$ it realizes every five-letter cost from 976 through 8631. Hence the finite menu attains the full budget when $976\le B\le8631$, and it beats all remaining cases for larger budgets. This proves the asserted value and the qualifications about ties.

## 4. A finite return to the short family

Take $B=630000$ and $R=1000000$. This gives $x=0.63$ strictly between $x_1$ and $x_2$. The following is the exact envelope at **every integer** $r\ge104$. Each row names the winning endpoint or endpoints. The six-cycle row includes all earlier indices allowed by Theorem 2's plateau rule.

| Inclusive lengths $r$ | Winning endpoint |
|---:|:---|
| $104$ to $10\,175\,668$ | short 6E3E, $n=499929$ |
| $10\,175\,669$ to $10\,362\,747$ | long 4238, $j=3,\ q=9958$ |
| $10\,362\,748$ to $10\,926\,770$ | long 4238, $j=4,\ q=9959$ |
| $10\,926\,771$ | long residue 4 and short 6E3E, tied at $68\,961\,928$ |
| $10\,926\,772$ to $11\,577\,215$ | short 6E3E, $n=499929$ |
| $11\,577\,216$ and above | ordinary 597F, endpoint $n=499930$ |

For verification, collect all integer corners of the 28 candidate functions, including the fixed-match corrections. Between consecutive corners the functions are affine. For every pair of nonparallel lines add the floor of the intersection and its successor as possible interval cuts. These additional cuts isolate an integer tie if there is one. The endpoint comparisons on each resulting interval determine the entire interval by linearity. Above the final corner every score is constant. This proves the profiles by finite arithmetic without sampling a subset of lengths.

## Reproduction

Run the following from this folder with Python 3.10 or later.

~~~sh
python -B check_strips.py
python -B check_six.py --census ../../data
python -B check_joint.py --tables --at 630000 1000000 10926771
~~~

The last command independently replays 48 ordinary placements and the 28 base placements of the menu. It checks the necessary inequalities, the entire finite profile in Section 4, and a rational grid with intersections and open intervals in the scaling diagram. The rational checks supplement the algebraic proof in Section 2. The optional flag --tables additionally verifies the minimum costs from the square records and the companion five-letter table. The default locations are ../../data/branches.csv.gz and ../budget/data/ray-counts.csv.gz, overridable with --ordinary and --counts. Without --tables the script uses the displayed minimum costs. The claims about exclusion depend on the original square census and prior upper bounds. None of these three scripts reruns the entire census.

