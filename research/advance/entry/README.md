# Exact time of entry for a legal future

Run `python -B advance/entry/entry.py` from the research bundle. The result depends on the physical rule and the reference words in [locality.py](../local/locality.py). The independent check [onset_check.py](../local/onset_check.py) has no imports from this repository. Both use standard Python and integers. All tests must run with assertions enabled.

## Hypotheses and conclusions

At the checkpoint normalize the ant to the origin facing north. Write $m$ for the **entire** current black population, $E$ for the first time from this checkpoint at which all future readings form a cyclic phase of $W^\infty$, and $N_k$ for the number of starts at or after the checkpoint that are absent from the cyclic length $k$ language. Use the pre-turn reading, with white 0 turning right. The time of entry includes free choice of rotation, phase and translation, with the heading and position trace determined by the readings. This agrees with [Ke's definition](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/factor_language/paper/main.tex#L190-L201). His [Theorem B](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/factor_language/paper/main.tex#L214-L220) gives $E\le12m+212$ for a 10-legal future and proves slope 12 optimal. In the same source the intercept is listed among [the open optimizations](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/factor_language/paper/main.tex#L836-L847).

For finite $m$, any one of $N_9=0,N_{10}=0,N_{11}=0,N_{12}=0$ implies the other three. An initial condition with this property exists exactly at $m\ge11$. For each such $m$ the **unique latest** normalized seed has
```math
 E_{\max}(m)=
 \begin{cases}
 12m-97,&m\text{ odd},\\
 12m-106,&m\text{ even}.
 \end{cases}
```
Thus the optimal common intercept at slope twelve is $-97$. The sole external step in using the basin for *all* finite 9-legal starts is [the 9-legal attraction proof](../local/NINE-LINEAR.md), whose nonstandard-component exclusion does not invoke the time bound. For the 10-legal version one may alternatively use the attraction implication in Ke's theorem.

For any finite start, $N_{13}=0$ is equivalent to $E=0$. Thirteen is minimal for this immediate conclusion, since the latest seed at $m=11$ is 12-legal and has $E=35$. For all finite starts the last bad starts for lengths 9 through 12 agree. At every length $r\ge13$ the last bad start is $E-1$, with $-1$ denoting an empty set and $+\infty$ an unbounded set of starts. These statements follow by applying the two suffix criteria at each time. Neither assumes convergence of an arbitrary finite seed.

For an exact $E=e$, the minimum mass $\mu(e)$ has initial entries
~~~text
e =  0..17    11 14 14 14 14 13 14 15 14 13 12 11 12 13 12 13 13 13
e = 18..41    12 12 11 12 13 12 13 13 14 14 14 13 14 15 14 13 12 11 12 13 12 13 13 14
~~~
The second row repeats with two added per repetition. The starting index 18 is optimal since $\mu(41)\ne\mu(17)+2$. Every mass $m\ge\mu(e)$ is possible by adding unvisited black cells. These are available in arbitrary finite numbers because a finite prefix followed by a drifting periodic tail misses infinitely many cells.

Let $C(m)$ count distinct **infinite readings** with a 9-legal future for a prescribed mass $m$. For $m=11,12,13$ it equals $5,21,49$. For every $m\ge27$ it equals $78m-1243$ for odd $m$ and $78m-1239$ for even $m$. Different unused cells do not produce additional readings. No counting is taken modulo time shift.

## 1. Build only the basin of the target

Start with the 104 standard length-149 words. At each known word $v$ try both $bv$ of length 150. Keep the edge from $u=(bv)[:149]$ to $v$ precisely when the first nine bits are standard and the entire 150-word is physically realizable, as checked by alternation on successive visits. Add $u$ if it is new and continue to closure. Every eventual-standard 9-legal physical stream gives a path to the standard cycle. We prove the converse below.

The resulting 925 vertices and 932 edges have just two cyclic components, the standard 104-cycle and the 24-cycle of $T$ from [locality.py](../local/locality.py). The verifier checks the edges internal to these two cycles, contracts them and topologically sorts the remaining graph. The standard cycle has no exit. Every 12-block in every vertex is standard. Every nonstandard vertex with an edge into the standard cycle starts with a bad 13-block. This proves the two suffix assertions once eventual entry is known. The program also rebuilds the basin using 12 and 13 directly.

## 2. A finite test for long returns

It remains to prove that no long-range constraint on a physical cell has been lost. At a vertex $u$, follow the first 149 readings in the normalized frame. In 504 cases the starting cell is revisited. The latest first return is at step 120, and every return has the required opposite bit. For each of the remaining 421 vertices the verifier checks that **no** continuation in this graph ever returns to that cell.

To see why this is finite, traverse all simple paths from the vertex. Each begins in the normalized frame and emits the first bit of each successive vertex. When a cyclic component is entered, add its displacement vector, in the current frame, to a list. For every subsequent path position $z$, test
```math
 -z \notin \mathbb N d_1+\cdots+\mathbb N d_j.
```
The test includes the new vector already at the point of entry. There are at most two vectors. The 24-cycle has axial displacement of length two, the 104-cycle diagonal displacement with both coordinates of absolute value two. Their full turns preserve heading, and the two directions are linearly independent. Solve the displayed two-dimensional equation using divisibility and sign tests. At time zero there is at most one nonzero vector and no nontrivial return. The numbers of positive-time tests with zero, one and two vectors are 30,390, 54,604 and 7,696 respectively.

Any walk prefix is a simple path with complete turns inserted in the cyclic components it has reached. Deleting a turn preserves the heading and shifts all later positions by the displacement of that turn. The test covers every deleted multiplicity. In particular a position at a repeated vertex is already covered at its first occurrence. Thus the first-return test is complete and applies independently at every vertex along any infinite path. All consecutive visits to a given cell have opposite readings. Assigning each visited cell its first reading therefore realizes the path. A path reaching the standard cycle needs only finitely many first-black cells by the next step.

## 3. Costs and transfer

For a standard phase take the black first reads in six periods. This is a candidate seed. For each phase, replay its first period, compare the state at the end with the translated state at the beginning, and check that the finite symmetric difference misses every strictly future copy of the period footprint. All 104 checks pass. Consequently no later first-black cell is needed. Every candidate cell is read as black at its first visit within the first six periods, so all are necessary.

To prepend a step to a realized future, the new cell either occurs again or it does not. If it does, the suffix's first reading there was the opposite of the prepended bit. The minimal initial population changes by
```math
 c(u)=
 \begin{cases}
 1 & u_0=1,\\
 -1 & u_0=0\text{ and there is a return},\\
 0 & u_0=0\text{ and there is no return}.
 \end{cases}
```
The numbers for $1,-1,0$ are $437,243,245$. The sum around $T$ is 2, that around $W$ is zero. The formula is exact for every continuation by the return argument.

Let $P_{e,u}(z)$ count readings of exact onset $e$ beginning at $u$, by their minimal mass. Start at $e=0$ with one monomial per standard vertex and zero elsewhere. For $e>0$ set the standard entries to zero, and otherwise use
```math
 P_{e,u}(z)=z^{c(u)}\sum_{u\to v}P_{e-1,v}(z).
```
An infinite reading determines its path uniquely by overlapping 149-blocks. The first visit to a standard vertex is precisely the true onset, since that cycle has no exit. Thus the recursion counts readings without duplication.

The program checks the **vector** identity $P_{162}=z^2 P_{138}$, coefficient by coefficient. Since the update is the same at every positive time, this proves the identity with any common nonnegative shift of both indices. Direct checks down to the initial phase give the earliest start 47 for the scalar sum $P_e=\sum_u P_{e,u}$ and 18 for its smallest exponent. This proves the table above. Also
```math
 \sum_{e\ge0}P_e(z)=\sum_{e<47}P_e(z)+\frac{\sum_{47\le e<71}P_e(z)}{1-z^2}.
```
Over the common denominator $1-z^2$ the numerator has coefficients, in degrees 11 through 29,
~~~text
5 16 23 28 14 2 3 10 6 4 1 6 6 7 11 6 4 3 1
~~~
Their even and odd sums are 82 and 74. Taking cumulative coefficients gives $C(m)$ and its two formulas.

## 4. Extremizers

The rows of the minimum table give $e\le E_{\max}(\mu(e))$ immediately. After adding 24 to $e\ge18$ both sides increase by 24. The maximum is strictly increasing in $m$, and equality occurs at $e=35+24j$ and $e=38+24j$ for $j\ge0$. The coefficient of the least monomial is one there, checked directly through 162 and then by the recurrence. At maximum onset every black cell is necessary. Both reading and normalized initial set are unique.

Write $R=000011000011011000011011$, $b=00001100001$. At odd mass $m=11+2j$ the maximizing word is $R^{j+1}bW^\infty$. At even mass $m=12+2j$ prepend $011$. These are verified directly until seven copies of $R$ cover the first 149 bits within the axial repetition. Inserting further copies then inserts full 24-cycles of cost two, leaving the initial offset and terminal part unchanged.

~~~text
python -B advance/entry/entry.py --mass 11 --points
python -B advance/entry/entry.py --mass 1000000000001
python -B advance/entry/entry.py --onset 1000000000001
~~~

The compact answer has constant many terms. Request explicit points only when a list containing $m$ coordinates is appropriate. A second, independent proof using infinite first-read rays rather than the no-return test is in [ONSET.md](../local/ONSET.md).

