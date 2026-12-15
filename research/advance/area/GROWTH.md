# Global growth of the enclosing rectangle before entry

Let $S$ be a finite initial black set. The ant, $W$, $N_k$ and $E$ are as
in [SQUARE.md](SQUARE.md). Use $N_k(T)$ for the count in the first $T$
letters only. Let $P_i$ be the head position before read $i$. Write
$d_T$ for the sum of the two coordinate spans of
$S\cup\{P_0,\ldots,P_T\}$. A span is maximum minus minimum.

**Theorem 4.** Take any finite $T\le E$, allowing $E=\infty$, and put
$K=N_{21}(T)$. Then
```math
 \boxed{\quad 15(d_T-d_0)\le7K+148.\quad}                             \tag{1}
```
Consequently
```math
 \boxed{\quad T\le \frac{13}{12}\left(d_0+\frac{7K}{15}+40\right)^2
             +130935(K+1).\quad}                                    \tag{2}
```
For a seed of radius $R$, one can put $4R$ in place of $d_0$.
If $E$ is finite, (2) bounds every $N_r$ by putting $T=E$ and using
the whole-trajectory $N_{21}$ on the right. For a fixed seed with
$E=\infty$,
```math
 \liminf_{T\to\infty}\frac{N_{21}(T)}{\sqrt T}
       \ \ge\ \frac{15}{7}\sqrt{\frac{12}{13}}.
```
These are sufficient bounds. Neither of the numerical coefficients
in (1) is claimed optimal for whole trajectories.

This strengthens the earlier [escape estimate](../compact-eight/ESCAPE.md)
using a different accounting of failed standard predictions. Clusters
of isolated bad starts are dealt with together. To bound the cost
of a short gap we can also use some of the succeeding good window.
A self-contained finite verification is
`python -B growth.py` from this directory. See
[the code](growth.py) and [the reference output](growth.txt).

## 1. Local enclosure costs

Consider an interval of $n$ steps from time $a$. We may know extra
subsequent letters. Form the box $A$ of the positions $P_a,\ldots,P_{a+n}$
including the endpoint. Form $D$ from $P_a$ and all sites whose first read
since time $a$ is black in the **whole known word**, including the extra
letters. Every such site was black at time $a$ and so was initially black
or previously visited. In particular $D$ lies in the enclosing rectangle
at time $a$. If $s$ denotes the sum of spans, the growth over these
$n$ steps is at most
```math
 c(A,D)=s(\operatorname{box}(A\cup D))-s(D).                           \tag{3}
```
This follows in each direction by comparing extensions beyond the
corresponding side of the old rectangle. Absolute position and rotations
through multiples of $90^\circ$ do not affect the cost.

Call a start good when its length-21 window is a cyclic factor of $W$.
For arbitrary words of length $0,\ldots,10$ the maxima of (3) are
```math
 (0,1,2,2,2,3,4,4,4,4,4).
```
If all $n$ starts are bad and the next is good, with its full window
available as extra letters, the maxima for $n=0,\ldots,9$ are
```math
 (0,1,1,2,2,2,3,3,3,3).
```
To check either row, extend by either bit at new sites and only the
opposite of the previous bit at repeated sites. For the second row
also append each possible good word and test physical compatibility
and the specified bad starts.

Charge a length $n$ by its excess $15\Delta d-7n$. A full arbitrary
block of ten steps has excess at most $-10$, and a remainder has
excess at most 18. For a run of bad starts immediately before a good
start, split off ten-step blocks on the left and use the second row
for the remainder. Its excess is at most 9.

## 2. Grouping good starts

The cyclic factors of length twenty have distinct phases. Consecutive
good starts follow a common phase, since their overlap has that length.
Group successive runs of good starts into one group as long as a single
bad start separates them. Two groups are separated by $b\ge2$ bad
starts. A group has $e$ isolated bad starts within it.

Take the last start of the group's **first** good run as local index
zero and let $i$ be the phase there. The beginning of the group is
$\ell\ge0$ steps before this index. Let $w$ run from index zero
through the end of the group's last good window. Write
$a=|w|-21$ for its last good start.

Here is the enumeration of possible $w$, allowing any physically
compatible board and temporarily omitting the $\ell$ preceding steps.
Start with the 104 good words and retain each as a possible endpoint.
The first extension must be by two bits, making a bad window and then
a good one, since the first run has ended. Thereafter extend either by
one good window or by a bad and a good one. At every stage test that
successive readings of each site alternate. The full tree is finite.

|$e$|0|1|2|3|
|---|---:|---:|---:|---:|
|contexts|104|114|14|9|

The maximum length of $w$ is 93. This is also a direct verification
of the bounded isolated-exception situation in the
[length-fourteen argument](../local/LOCALITY.md).

## 3. From one group to the next

Charge from the first good start of one group up to, but excluding,
the first good start of the next. This interval has $e+b$ bad starts.

For $2\le b<20$, take a second good word starting at $a+b+1$.
Its overlap with the final good window in $w$ has length $20-b$.
Require matching bits and exactly $b$ intervening bad starts, and
test physical compatibility. In (3) include this extra good word
in determining $D$. The length charged is $\ell+a+b+1$.

For $b\ge20$, append to $w$ the complement of the bit predicted by
its last good phase. This is forced by the bad start at $a+1$.
For now charge only $\ell+a+21$ steps, through the **position**
of the mismatch. Include its actual bit in determining $D$.
There remain $b-20$ arbitrary steps, beginning with the mismatch
read itself.

Discard incompatible words. For these two tests together the numbers
before adjoining the preceding $\ell$ steps are $540,396,34,9$
in order of $e$. Section 4 explains how all preceding lengths are
included. The resulting maxima for the short gaps are

|$e+b$|8|9|10|12|13|14|15|16|17|18|19|20|21|22|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|cost|2|4|3|3|6|6|7|6|6|8|7|6|7|9|

All omitted totals are impossible. Each column gives
$15\Delta d\le7(e+b)$. For the long gaps the maxima on the charged
part are
```math
 (m_0,m_1,m_2,m_3)=(7,8,9,9).
```
Use the arbitrary-step bound for the remaining $b-20$ steps.
Since $15m_e+18\le7(20+e)$, we again get $15\Delta d\le7(e+b)$.

## 4. Why the preceding length has a finite check

Use a fixed coordinate frame in which the phase-zero pose is the
origin facing north. Write $p_j$ for its two-sided standard path.
On one period $-8\le x\le0$ and $-1\le y\le4$, with
$p_{j+104}=p_j+(-2,2)$. For every black read there is an earlier
visit to that site at most 116 steps before it. To check this look
back through four periods. The abscissa ranges exclude any more
distant visit from a period earlier than those four. The single-site
lists also verify alternation.

An enumerated tail from index zero in Section 3 has at most 113
letters. With starting pose $p_i$, all its positions have
$-65\le x\le57$ and $-58\le y\le61$ because the two movement axes
alternate. Prepend the standard path from $p_{i-\ell}$ up to $p_i$,
omitting the read at $p_i$ from this prefix.

For $\ell\ge42\cdot104$ the earliest 116 steps and everything
preceding them are strictly to the right of and below the entire
tail. Replacing $\ell$ by $\ell+104$ changes none of the contacts
with the tail. The prefix's required black sites all occur within
its first 116 reads, so their set and the initial point shift by
$(2,-2)$. There is at least one required black site in the tail
whenever this long prefix is compatible. Indeed the first mismatch
with the standard prediction occurs immediately after its initial
21 good letters. A repeated site could not give this mismatch,
by the last observed bit. A standard prediction of black would
already have such a previous visit. Thus the first mismatch reads
a previously unvisited black site, relative to this interval.

Consequently the largest abscissa and smallest ordinate in $D$
shift by $2,-2$, and the opposite extrema are unchanged. The same
holds for $A$, since the relevant outer extrema of the standard
prefix occur within its first period. Physical compatibility and
(3) are unchanged. Thus the range $0\le\ell\le4471$ is sufficient.

For an efficient check, store the first bit of each site in the
enumerated tail. In the preceding road record each site's nearest
visit strictly before the tail. As $\ell$ grows, that first
tail bit must be opposite to the nearest preceding bit as soon as
the latter is included. A failure excludes all larger $\ell$.
A first-black requirement in the tail contributes to $D$ only
until the first such contact. Adjoin to these requirements the
prefix's own first-black box and its starting point. For lengths
at least $116+104$ the latter box is a translate of the one for
length $\ell-104$ by the same 116-step test. This is exactly
`prefix_table` and `all_prefixes` in the verifier.

## 5. Prefix ends and the resulting time bound

If there is no good start, $T\le K+20$. For $T\ge20$ there are at
least two full arbitrary ten-step blocks, so
$15(d_T-d_0)\le7T-20+18\le7K+138$.
For $T<20$ the two short blocks give growth at most eight.

Otherwise the initial string of bad starts before the first
group has excess at most 9. Every completed transition has
nonpositive excess relative to seven times its number of bad
starts by Section 3.

Take the last group and let $b$ be the number of bad starts after
its last good start. If $b>0$, its next mismatch is known. The
long-gap test through the mismatch position applies, irrespective
of the size of $b$, since it used only the first bad start there.
Exactly $b$ further steps lead to $T$. Hence the excess for this
last group is at most
```math
 \max_{0\le e\le3}(15m_e-7e)+18=139.
```
With the initial 9 this gives 148.

If $b=0$, extend the reading beyond $T$ until the next mismatch
of the final good phase. This mismatch must exist because the last
good start is strictly before $T\le E$. Continue the last good run
up to that mismatch, without adjoining another isolated bad start.
The resulting local test is again the long-gap test through the
mismatch position. It bounds a possibly longer interval containing
the remainder of our prefix by $m_e\le9$. This gives excess at
most $135+9$ including the initial part. This use of the actual
future is why (1) is stated through $E$.

Finally take the enclosing rectangle as $Q$ in [Theorem 1](PACKING.md).
Its enlarged site count is at most $(d_T+30)^2/4$ by the arithmetic
mean inequality for its two side lengths. Every read under
consideration is in $Q$, so (1) implies (2). The limit assertion
follows by dividing (2) by $T$ along any subsequence where
$K/\sqrt T$ stays bounded.

