# The sharp lower loss at every window length

Use the notation of [the uniform error theorem](REMAINDER.md). This appendix determines
```math
D^-(r)=\max_{B,R\ge0}\bigl(F(B,R,r)-J_r(B,R)\bigr)
```
over integral constraints. A maximizing pair can be recovered without searching over budgets or radii. The formulas use the [positive profiles](../strips/STRIPS.md), [ordinary root law](../strips/STANDARD.md) and the compact [joint menu](../joint/solve.py).

## 1. Result

Write $C_r$ for the intercept of the budget winner **453A** in [the cyclic table](../strips/budget-coefficients.csv). Put
```math
D_0(r)=\max\{14489,\ 10903+\min(r,20592)\}.
```
For $k\in\mathbb Z$ let $H_k=6912k-158072$. Set
```math
h=\frac{6r+307150}{6912},\qquad
U(r)=\max_{k\in\{\lfloor h\rfloor,\lfloor h\rfloor+1\}}
\left[2752\left(k+\frac{11}{63}\right)+4r-\max(H_k,149078+6r)\right].
```

| Length | $D^-(r)$ |
|---|---|
| 5 | 35 |
| $6\ldots103$ | $r-C_r$ |
| $104\ldots149195$ | $D_0(r)$ |
| $149196\ldots397611$ | $\max(31495,U(r))$ |
| $397612\ldots449461$ | At most 24 evaluations in Section 4 |
| $449462$ and above | $1114952/7$ |

The first plateau at 31495 starts at 20592. Before 152316 exactly three intervals rise above it, namely $149196\ldots149377$, $150236\ldots150753$ and $151276\ldots152129$. From 152316 through 397611, $D^-=U$ and
```math
D^-(r+1152)=D^-(r)+448
```
if both arguments lie in that range. The loss can decrease between successive lengths. At 397611 it is $7982636/63$ and at 397612 it is $126708$, where the two-term expression first falls short after this period of validity.

## 2. Baseline and short windows

Since $F=\max(S,L,O)$, maximize each of $S-J,L-J,O-J$ separately. Let $v=\lceil a\rceil$ and $u=\lceil63b\rceil$. For the short and long terms respectively, guaranteed constraint pairs are
```math
(v,2v-1),\qquad
\left(u,\left\lfloor20(u-1)/63\right\rfloor+1\right)
```
whenever the corresponding rounded budget is positive. This follows from $2a$ integral and $R>20(u-1)/63$. A zero target needs no witness.

**Lengths below 104.** To check a proposed upper loss $D$, it suffices to find a witness at the indicated guaranteed pair whose score is at least $\nu_r v+r-D$ or $g_r u/63+4r-D$, respectively. The [checker](lower_profile.py) takes prefix maxima in rounded budget over the retained roots. A row of cost $f$ and radius $\rho$ becomes available from $\max(f,\lceil(\rho+1)/2\rceil)$ or $\max(f,1+\lceil63(\rho-1)/20\rceil)$, respectively. It verifies the first two lines of the result table for $v\le224$, $u\le2531$ and additionally $u\le4054$ when $r=5$. The $O$ term never exceeds $6r\le D$ here.

For $v\ge225$ use $X_v$ of mask 453A. At $r=5$ it attains its cost, and thereafter through 103 it gives $\nu_r v+C_r$. For $u\ge2532$ take long residue 4 at $q=\lfloor(u-2532)/63\rfloor$, feasible by the uniform theorem. For $6\le r\le103$ its root score $I_4(r)$ satisfies
```math
2594g_r/63+4r-I_4(r)<r-C_r
```
by the cyclic table and the recorded root values. This bounds $L-J$ since $b-q\le2594/63$. At length five every long residue of root cost $f_j$ is available at $\lfloor(u-f_j)/63\rfloor$ once $u\ge3992$. Use the actual certified roots, including the shifted residue 7. Over 63 consecutive budgets the largest $20+\min_j((u-f_j)\bmod63)$ is 35, at $u\equiv53\bmod63$. The pair $(12653,4017)$ realizes the loss 35. For each fixed $r\ge6$ the budget winner $X_B$ at sufficiently large $B$ and $R=2B$ realizes the short loss $r-C_r$, with $C_r=r-14489$ for $r\ge104$.

**Baseline at $r\ge104$.** The second part of $D_0$ comes from $(B,R)=(198,396)$. Every qualifying menu row has $E\le12065$, and **1413** at $(0,16)$ attains 12065 from length 104. Thus $S-J=10903+\min(r,20592)$ there. We now bound $S-J$ by $D_0$ at all parameters.

* For $1\le v\le198$ a finite witness at $(v,2v-1)$ has $N_{104}\ge116v-10903$, as checked from the menu. Use monotonicity in $r$.
* For $199\le v\le231$ the checker finds a one-cycle root with cost at most $v$, radius at most 150, length plus one at least 6390 and $N_{104}-104\ge116v-14489$. At its allowed endpoint the growing length plus one is at least $104v-1514$. The root law therefore gives the desired bound through this length. Later the loss is at most $14489+1514<D_0(104v-1514)$.
* For $v\ge232$ the placement $X_v$ suffices through $r_0=104v-23164$. For $232\le v\le332$ and $r>r_0$, use **45B2** at $(-139,-122)$ with $v-70$ insertions. Its score is at least $12240+2\min(r,104v-1300)$. Before the displayed minimum saturates the loss is at most $12v+10924\le D_0(r_0)$. Afterwards it is at most $12v-9640<0$.
* For $v\ge333$ and $r>r_0$, use **B14E** at $(-140,-122)$ with $v-71$ insertions. Its score is at least $17525+3\min(r,104v-1175)$. The loss is at most $28803-92v<0$ before this minimum saturates and is negative afterwards.

For $O$, take the minimum-cost root in [the ordinary witness table](../strips/JOINT.md) with $p=p(B)>0$. When its radius $\rho$ is allowed, its endpoint scores at least $pT+e-52p(\rho+1)-1>pT$ by the six explicit profiles. Otherwise $R\le146$. If $b=R/20$ or $r\le1040b$, the inequality $L\ge O$ follows from $2752b\ge2\min(r,52R)$ in the relevant case. In the remaining case $L=6912B/63\ge6912m_p/63>52p\cdot146$ using the six minimum costs $m_p$.

## 3. Removing small long-family budgets at $r\ge104$

For $u\le132$ the bound $L\le6912u/63<14489$ suffices. For $133\le u\le2531$ the array **COVER** in [the checker](lower_profile.py) supplies 16 consecutive budget intervals and one witness per interval. At the first rounded budget it checks feasibility under the guaranteed constraints. At the last budget $u_1$ it checks
```math
N_r\ge2752u_1/63+4\min(r,1040u_1/63)-D_0(r).
```
It suffices to check the endpoints 104, 3586, 20592 and $1040u_1/63$, using the real piecewise-linear extension of $N_r$. Between consecutive endpoints the right side is affine and the left side concave. Beyond the largest endpoint the right side is constant.

Now suppose $u\ge2532$ and put $q=\lfloor(u-2532)/63\rfloor$, $\tau=1040b$, $w=\min(r,\tau)$. The long residue-4 witness has four lengths plus one equal to $1040q$ plus $5646,6406,6422,6982$. Through the first corner its loss is at most $2752\cdot2594/63-99864<14489$. From there to the final corner the loss is nondecreasing, as the target slope is four. At that corner the loss is at most $2752\cdot2594/63-125320+4\cdot6982<D_0(5646)$. A strict improvement over $D_0$ requires
```math
r>1040q+6982,\qquad w>\tau-35840. \tag{1}
```

For $2532\le u\le3822$, use a five-cycle witness from the following table, advanced to its radius endpoint.

| $u$ | Mask | Anchor | Intercept $c$ |
|---|---|---|---:|
| $2532\ldots2802$ | D62C | $(-142,-121)$ | 91816 |
| $2803\ldots3329$ | 257F | $(-140,-122)$ | 107643 |
| $3330\ldots3822$ | 8B2F | $(-142,-123)$ | 129328 |

Under (1) every fixed match is saturated and each growing length plus one is at least $\tau-5500$. Consequently $J\ge c+5\min(w,\tau-5500)$. In the first part of the minimum the loss is at most $2752b-w-c$, and in the second at most $1712b+27500-c$. Both are bounded by $1712u/63+35840-c<D_0(1040q+6982)$, a finite check.

For $u\ge3823$ but $b\le162$, condition (1) implies $r>20592$. The six-cycle witness is available. If $w\le\tau-5444$ it gives $149078+6r$, so the loss is below $672\cdot162-149078+2\cdot35840<31495$. Otherwise it gives at least $130164+6w$, so the loss is below $672\cdot162-130164+2\cdot5444<31495$. All improvements thus require $b>162$.

## 4. At most 24 comparisons

For $104\le r<449462$ the following rule works even where a simpler expression appeared in the result table. Start with $D_0(r)$. For
```math
d\in\{-15,-13,-11,-9,-7,-5,-3,-1,1,3,4\},\qquad
z=\min(d/20,11/63)
```
put $a_d=\lfloor r/1040-z\rfloor$. Evaluate at $k=a_d,a_d+1$ whenever $k\ge162$. For $d=4$ also evaluate at $\max(162,\lfloor h\rfloor)$ and $\max(162,\lfloor h\rfloor+1)$. Use
```math
\begin{aligned}
b&=k+z,\qquad (B,R)=(63k+\lceil63z\rceil,20k+d),\\
s_i&=t_i-7280+104\lfloor d/2\rfloor,\quad
(t_i)=(1888,3079,3793,4950,4952,6416),\\
Y_d(k)&=149078+\sum_i\min(r,1040k+s_i),\\
G_d(k)&=2752b+4\min(r,1040b)-\max(H_k,Y_d(k)).
\end{aligned}
```
Then $D^-(r)$ is the largest of the baseline and the evaluated numbers $G_d(k)$. If a comparison strictly beats the baseline, the displayed constraints for that comparison attain its long loss. The largest loss at every $r\ge449462$ is already realized at $(27227,8644)$ by the uniform equality theorem.

**Why these offsets suffice.** A strict improvement can be examined at the smallest pair $(\lceil63b\rceil,\lceil20b\rceil)$ giving the same $b$. Indeed $b$ originally equals at least one of $B/63,R/20$. Write $k=q+41$, so $k\ge162$ and $-52/63<b-k\le11/63$. Hence $R=20k+d$ for $-16\le d\le4$. Under (1), $J$ there is $\max(H_k,Y_d(k))$. The long residue 4 is saturated at $H_k$. All other long onsets are strictly smaller by the intercept comparison in [the uniform theorem](REMAINDER.md), since $B\le63k+11$. Short onsets are at most $49799+110(20k+4)<H_k$. The [joint exclusion](../strips/CORNERS.md) applies since $B\ge8717,\ R\ge1664$. For $r\le1040q+6982$, the expression $L-\max(H_k,Y_d(k))$ is at most the loss against residue 4 and hence at most the baseline. We may therefore use the expression at all lengths tested.

For each fixed $k,d$ raise $b$ to $k+z$, increasing the target with the two comparison scores unchanged. Each even $d<4$ has the same $Y_d$ as $d+1$, which gives a larger $b$. The remaining eleven offsets are precisely those stated.

**Plateau.** If $Y_d(k)=149078+6r$, the score $G_d(k)$ is bounded by the corresponding expression in $U(r)$ evaluated at this $k$. As a function of $k$ that expression increases until $h$ and decreases thereafter. At the two indicated integers clipped below at 162, $1040(k+11/63)\ge r$ throughout $r\le449461$. This follows already from $1040(h-1)>r$. Thus the actual $d=4$ evaluations dominate the two bounds there, even when their own $Y_4$ is below its plateau.

**Off the plateau.** Fix $d$ and put $\Delta=1040b-r$, $e_i=1040z-s_i$, $A=\max_i e_i$. Then $Y_d$ is below its plateau only for $\Delta<A$. One has
```math
L-Y_d(k)=Q(\Delta)=\frac{42}{65}(r+\Delta)-149078
           +\sum_i\max(\Delta,e_i)-4(\Delta)_+.
```
The $e_i$ are positive. This function increases up to zero on the negative half-line, and is convex on $[0,A]$. Directly $Q(A)<Q(-1040)$, equivalently $(172/65)A<\sum_i e_i-672$. Also $\sum_i e_i\le18914$. In particular
```math
Q(\Delta)\le Q(0)\le42r/65-130164. \tag{2}
```
The other function $L-H_k$ is constant up to $\Delta=0$ and nonincreasing thereafter. Their minimum is $G_d(k)$. The adjacent integers $a_d,a_d+1$ give $\Delta$ in $(-1040,0]$ and $(0,1040]$, respectively. If the minimum at either is $L-H_k$, no later index can beat that value. Otherwise convexity and $Q(A)<Q(-1040)$ bound all later off-plateau values by the two tests. Earlier values are covered by monotonicity below zero. If $a_d<162$, (2) is already below 31495 since $r<1040(162+11/63)$, and below the baseline even for shorter lengths.

## 5. The long interval with period 1152

Improvement over $D_0$ requires $r>1040\cdot162-35840=132640$. Through $r=397611$, the two adjacent integers at $h$ satisfy $1040k-r\ge5184$ by using $k\ge h-1$. Thus at $d=4$ both are on the plateau whenever tested. The function $U$ increases by 448 under $r\mapsto r+1152$, since each tested $k$ increases by one. The right side of (2) gains more than 448. Checking $U(r)\ge42r/65-130164$ on the last 1152 lengths ending at 397593 therefore proves the inequality for every earlier length. The 18 remaining lengths through 397611 pass the exact 24-comparison test. At 397612 the expression $U$ first loses in this range.

Finally, the checker compares $U$ to 31495 on the 1152 lengths immediately preceding 149196, the short transition through 152315, and the next 1152 lengths. The shift identity extends both outside blocks and gives the three intervals in Section 1. Whenever $U$ exceeds the baseline in the stated range both tested indices are at least 162.

## Reproduction

~~~sh
python -B advance/remainder/lower_profile.py
python -B advance/remainder/lower_profile.py --at 397612
~~~

The default command checks the interval witnesses, exact inequalities and period transitions. It also compares selected lengths with a direct scan over all nearby integer offsets and verifies returned witnesses using the joint query. These sampled checks supplement the uniform reductions in Sections 2–5.
