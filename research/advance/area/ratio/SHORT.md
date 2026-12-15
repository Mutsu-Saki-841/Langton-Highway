# Short denominators

Use the whole one-sided convention and notation of [the main theorem](README.md).
Here the multiplier must work even when $N_k=0$. If $N_k$ is infinite
there is no test, and $1\le k\le r$.

## Arbitrary initial colorings

The following completes the classification together with the main
theorem for $k\ge14$.

* Through $r=4$ every count vanishes. For $k=r\ge5$ the answer is one.
* For $k<r$, $k\le13$ and $r\ge5$, no finite multiplier exists, with
  the single exception $k=10,\ r=11$. In this case the exact multiplier
  is two and an infinite initial coloring attains it.
* Restricting to finite black seeds adds exactly two finite
  multipliers, $16/5$ for $10\to12$ and $9/5$ for $11\to12$.
  Both are attained. The $10\to11$ multiplier remains two,
  attainable only as a limit among positive finite denominators.

To verify the first cases, all words of length at most four occur. For
the following pairs, prepend bit $b$ to the infinite standard phase
$W_p^\infty$. At the initial position the first bad length is $k+1$,
and all subsequent positions are standard. Each example uses a finite
seed. By taking the first row one also gets a positive count at every
length from five on.

|$k$|$b$|$p$|
|---:|---:|---:|
|4|0|24|
|5|0|83|
|6|0|93|
|7|0|99|
|8|0|25|
|12|1|0|

For $k=9$ take $B^nW_{17}^\infty$ where
$B=010000111101000010$ and $n\ge1$. Its counts at 9 through 12 are
```math
 (1,n+1,2n+1,3n+1).
```
One copy of $B$ advances by $(1,3)$ with all reads at heights 0
through 2. The standard phase advances by $(2,2)$ with minimum height
$-1$. Both restore the heading. Thus the single checked seam suffices
for every $n$ and earlier copies contribute the cyclic counts per
period. These are finite seeds.

For $k=10,11$ and $r=12$, let $U_p$ be the rotation of the 28-bit
word $U$ at phase $p$. The reading
$01101000010000111101\,U_{26}^\infty$ has $(N_{10},N_{11},N_{12})
=(0,0,1)$. For $k=13,\ r=14$, use the limiting family
$U^nW_{23}^\infty$ of the main theorem. The inequalities
$N_{j+1}\ge N_j$ on the whole reading cover every indicated longer
length. In particular the row with $k=12$ works for the two smaller
denominators as well once $r\ge13$.

Lastly every physical 11-word with both 10-factors standard is
standard. Each bad 10-start spoils at most two 11-starts, giving
$N_{11}\le2N_{10}$. The reading $10\,U_7^\infty$ has counts $(1,2)$.
For the two infinite-coloring examples the verifier checks the first
seven $U_p$ copies. As in the main theorem, the seventh copy is beyond
the prefix and can see only the previous six copies. A new site is
assigned its specified first color, which may include further black
cells without limit.

## Additional conclusions for finite black seeds

The examples above still preclude finite multipliers in all the
negative cases except $k=10,11$ with $r=12$. The exceptions genuinely
require separate treatment. For finite black seeds we obtain
```math
\begin{aligned}
 N_{11}&\le 2N_{10}-1 &&(0<N_{10}<\infty),\\
 5N_{12}&\le 16N_{10} &&(N_{10}<\infty),\\
 5N_{12}&\le 9N_{11} &&(N_{11}<\infty).
\end{aligned}
```
A zero denominator in each case forces zero numerator.

The first inequality is sharp at **every** positive integer denominator.
By the [nine-letter result](../../compact-nine/README.md), when
$N_{10}$ is finite the reading eventually becomes standard, and its
last bad 10-start is the last bad 9-start. If this start is positive,
its predecessor is also bad at length ten. The two affected pairs of
11-starts overlap. If the last start equals zero it spoils only one
11-start. This proves the stated improvement by one. For $N_{10}\ge2$
the $B$ family above attains it. For $N_{10}=1$ use $1\,W_{21}^\infty$.
In particular the sharp pure multiplier two is a strict supremum here.

The [three-arm proof](THREE.md) proves both length-twelve bounds.
For $5N_{12}\le9N_{11}$ alone a [two-arm proof](FOLDS.md)
suffices. Both arguments work for any reading with a standard tail.
The lower examples are
$011\,M\,X\,B[:-1]\,W_{16}^\infty$, using the blocks of the
[nine-letter certificate](../../compact-nine/SPEC.md).
For $X=ACDBC^5DB$ the seed has 78 marks and counts
$(N_9,N_{10},N_{11},N_{12})=(1,5,9,16)$.
For $X=ACD$ it has 36 marks and counts $(1,3,5,9)$.

## Reproduction

Run `python -B short.py` to check these [examples](short.py), and
`python -B three.py` for the simultaneous upper certificate.
The cited nine-letter theorem is used only for the finite-seed
upper bounds. See [the examples transcript](short.txt) and
[the simultaneous check](three.txt).
