# Independent audit of the two-budget derivative

Give binary streams the topology of agreement on arbitrarily long prefixes. The ant is at the origin facing north. Write $X_{m,B}(k)$ for readings from at most $m$ black cells with at most $B$ bad length $k$ starts. Let $\mathcal U$ denote eventual coincidence with a phase of the 104-letter word $W$, and $U_{m,B}=X_{m,B}(k)\cap\mathcal U$. Negative budgets give the empty set. Take $k\ge1$ and keep it fixed in each derivative.

The auxiliary scripts in this directory use only Python 3.10+ and a literal $W$. Neither uses the main program or its tables.

~~~text
python -B seams.py
python -B exclude.py
~~~

[Seam verification](seams.py) and its [output](seams.txt) check physical attainability. [Exclusion](exclude.py) and its [output](exclusion.txt) check the independent finite searches for necessity. The second command explores 31,307,438 nodes plus 22 deterministic tests. No time limit or guessed terminal prefix is used to accept a branch.

## 1. Formula

For $1\le t\le 11$, let $c_t(k)$ be the following costs for **at most** $t$ new black sites. For $k\le6$ all costs vanish. For the next two lengths they are

| $k$ | $t=1$ | $2\le t\le7$ | $t=8$ | $t=9$ | $t=10$ | $t=11$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 4 | 2 | 1 | 0 | 0 | 0 |
| 8 | 8 | 4 | 2 | 2 | 1 | 0 |

For $k\ge9$ use

| New sites | Cost |
| --- | --- |
| 1 | $3k-16$ for $9\le k\le12$, then $\min(2k-4,k+35)$ |
| 2 through 9 | $k-3$ for $9\le k\le12$, then 11 at $k=13$, then $k-1$ |
| Exception to previous row | $c_9(9)=5$ |
| 10 | $k-7$ |
| 11 | $k-8$ |

With a prime denoting limit points in the ambient binary space and $D$ the derivative inside $\mathcal U$, the identity is

$$
 X_{m,B}(k)'\cap\mathcal U
 =D(U_{m,B})
 =\bigcup_{t=1}^{11} U_{m-t,B-c_t(k)}.
$$

## 2. Why the remote local problem is sufficient

A realizable stream $w$ determines the sites visited and the first bit read at each. Let $F(w)$ consist of sites first read black. Every realizing seed contains $F(w)$, which itself realizes the stream by induction on time. In particular $\mu(w)=|F(w)|$ is the minimum mass.

The space of seeds of cardinality at most $m$ is closed in the product of one bit per cell. Every finite read prefix depends on finitely many cells. The condition $N_k\le B$ is closed, since $B+1$ observed defects persist in a prefix neighborhood. Thus $X_{m,B}(k)$ is compact. Suppose distinct streams $w_j$ of this space converge to $w\in\mathcal U$. We have $w\in X_{m,B}(k)$. At their first differences $d_j\to\infty$, all of $F(w)$ has already been activated for sufficiently large $j$. A repeated site has fixed colour from previous visits. Therefore each first difference occurs at a fresh site read as 0 in $w$ and 1 in $w_j$. In particular $F(w)\subset F(w_j)$ and $u_j=\mu(w_j)-\mu(w)\ge1$.

Every old bad window of $w$ ends before $d_j$ for all large $j$, since $w$ is eventually standard. It suffices to count new bad windows by **ending index at least $d_j$**, even if the window starts before that index. This avoids both omissions and double counting.

Let time 0 in a moving frame be the last standard phase-zero time at or before $d_j$ in the reference stream. Put the ant there at the origin facing north by rotation and translation. One period displaces it by $v=(-2,2)$ with unchanged direction. In height $f(x,y)=-x+y$, the 32 periods just before time 0 start at $-32v=(64,-64)$. Earlier complete periods have height at most $-33\cdot4+13<-116$. The fixed finite prefix and a possible first partial period eventually lie below that same threshold. All prior contacts of sites at $f\ge-116$ are therefore known from the 32 periods and the shared initial part of the next period. This local frame applies to **any** eventual reference stream.

## 3. Necessity of the costs

Each first change must be at one of the 22 fresh positions in a standard period with the specified history. All read white in $w$. After forcing a black read there, the exclusion program maintains a map from each previously visited site to the colour due on its next visit. At other sites it tries white or black, charging a unit of new mass only for a first black. Every newly queried site is above the discarded past, and all of $F(w)$ has already appeared. This charges actual new seed sites. The extra cost in bad windows is accumulated by appending one bit at a time to the last $k$ bits, starting with the forced difference.

For $u_j=1$ the trajectory is deterministic until it returns to the discarded past. All 22 possibilities already meet their lower bounds for every $7\le k\le39$ after at most 187 reads, with minimum queried height $-2$.

For $u_j\ge2$ the following searches treat several budgets in the same tree.

| $k$ | Tested new-mass budgets | Nodes including closed branches | Maximum open depth |
| ---: | --- | ---: | ---: |
| 7 | 2 to 8 | 4,641,603 | 267 |
| 8 | 2 to 10 | 23,373,107 | 272 |
| 9 | 2 to 10 | 2,920,675 | 187 |
| 10 | 2 to 9 | 240,537 | 163 |
| 13 | 2 to 9 | 56,143 | 127 |
| 14 | 2 to 9 | 75,373 | 126 |

If $a$ new sites have been charged, the target for a branch is $c_{\max(2,a)}(k)$. This is nonincreasing in $a$. Once the target is met it holds for all larger admissible final budgets. On exceeding the largest tested mass the branch cannot realize any of those budgets. The program independently constructs every legal word mask and restores the board after every branch. A live branch reaching depth 2500 or dropping below $f=-116$ aborts the verification. Neither happens. The minimum queried height in these six trees is $-14$.

To extend the lower bounds, suppose $b\ge1$ new bad windows of length $h$ have been obtained. For fixed $k\ge h$ and sufficiently distant first differences, every one has a bad length $k$ window starting at the same position. The first of these starts can also be moved left by $1,\ldots,k-h$. Those windows still contain that bad $h$-word and still end at or beyond the first difference. The resulting lower bound is $b+k-h$. This extends 39 to all larger lengths for a single new site, 10 to 11 and 12 and 14 to all larger lengths for budgets 2 through 9, and 9 to every larger length for budget 10.

For $u_j\ge11$ only one new bad 9-window is required. Here the [finite-ink, fixed-mass nine-letter theorem](../../lean-nine/README.md) is essential. Restart at the fixed eventual onset $E$ of $w$. All $w_j$ have at most $m+E$ black cells there. If there were no 9-defect from that time onward, they would be standard after a common finite time depending only on this bound. Agreement for 104 more positions would then force agreement forever. Hence a 9-defect after this restart must occur. Its ending index is at least $d_j$ by the common prefix. Extension yields $k-8$ for all $k\ge9$. Smaller lengths have zero target here. This step does not need a finite search with unbounded extra mass.

Choosing $t=\min(11,u_j)$ now yields $\mu(w)\le m-t$ and $N_k(w)\le B-c_t(k)$, as required.

## 4. Physical attainability of all seven bridges

The bridge code lists triples $(p,A,q)$ and their exact added mass. After the shared 32 periods they prescribe

$$
 W[:p]\,A\,W[q:]\,W^\infty .
$$

To check the infinite tail, use the region

$$
 R=\{(x,y):x\le0,\ y\ge0\}\cup\{(-3,-1),(-2,-1)\}.
$$

The direct replay of $W$ from north at zero visits only this region and forces 13 black sites at first visits. At its end the board restricted to $v+R$ again has precisely those 13 sites translated by $v$. Since $v+R\subset R$, any board with this input on $R$ reads $W$ forever regardless of the exterior.

For each bridge the second replay checks every required colour in the 32 shared periods, the bridge and six more full periods after the stated suffix. At the terminal pose the same region test succeeds. The starting 13 black requirements are already provided by the old standard history, interpreted as colours at the beginning of the shared 32 periods. They are not charged to the added seed. All additional required black sites are fresh even when the whole shared prefix is included, and the changed trajectory never goes below $f=-2$ from phase zero onward. Its verified infinite continuation faces north and its terminal translated copy of $R$ lies in $f\ge0$. Therefore unrecorded earlier cells cannot affect replay. The [explicit coordinates](seams.txt) can be placed in the moving frame of any sufficiently distant standard period.

## 5. Exact cost for every length

For counting only, extend the left standard sequence to negative infinity. Let $p$ be the first disagreement with the left phase and $b$ the first position from which the right phase agrees forever. Both are checked in the script. A negative $b-p$ is possible because two phases can coincide on a short overlap. In bridge order the gaps $b-p$ are

~~~text
-7, -6, 2, 0, 36, 93, 72
~~~

A possible bad $k$-window must start between $p-k+1$ and $b-1$. For $k\ge b-p+39$, every such window is bad. If its start is at most $p-20$, its 20 standard bits just before $p$ force the next bit, contradicted at $p$. Otherwise it includes the disagreement at $b-1$ and at least 20 following standard bits forcing the preceding bit. Both arguments use the 104 distinct cyclic words of length 20. Thus the exact cost for large $k$ is $k+b-p-1$. The script enumerates every start that might be bad through $k=133$ and checks the lower envelope of the seven attained costs against the table for every $t$. All functions are affine with slope one from length 132, which closes the unbounded range.

For a fixed $k$ the physical insertion is chosen sufficiently far along the standard tail to provide all needed earlier letters, even when $k$ exceeds 32 periods. No old defective window is changed. For $w\in U_{m-t,B-c_t(k)}$, use a bridge of actual mass at most $t$ realizing the tabulated cost. Start from the minimal seed $F(w)$ and add its transformed sites. The resulting streams lie in $U_{m,B}$ and have pairwise different first disagreements tending to infinity. This gives the reverse inclusion by sequences of eventually standard realizations.

## 6. Iteration and scope

The derivative of a finite union is the union of its derivatives in the same ambient space. Applying the identity repeatedly gives

$$
 D^j(U_{m,B})=\bigcup_{t_1,\ldots,t_j\in\{1,\ldots,11\}}
 U_{m-\sum_i t_i,\ B-\sum_i c_{t_i}(k)}.
$$

For $k\ge9$, finite $N_k$ implies eventual absence of bad 9-windows. The finite-ink theorem applied at that time gives eventual standardity. Thus the entire compact space $X_{m,B}(k)$ lies in $\mathcal U$, and the iterated formula is also its ambient derivative formula. For $k\le8$ the displayed iteration is intrinsic to $\mathcal U$. The first-step identity covers all ambient accumulation points lying in $\mathcal U$. It does not assert eventual standardity of every finite seed at short lengths.
