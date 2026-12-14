# When does the exact window count equal the entry time?

We use zero-based time, the word \(W\), the black-set convention and the
notation \(N_r,E,\mu_r(n),\lambda(n)\) from [TINY.md](TINY.md).
A **reading** is a forward orbit of the ant with a finite initial black
set and finite \(E\). Its anomaly at width \(r\) means \(N_r<E\).
The opposite inequality \(N_r>E\) is impossible, since every start from
\(E\) onward is good.

## 1. Sharp threshold for individual readings

**Theorem.** The smallest anomalous count over all readings is

\[
 a(r)=\min\{N_r:N_r<E\}=
 \begin{cases}
 0&1\le r\le12,\\
 r-12&13\le r\le58,\\
 r-8&r\ge59.
 \end{cases}                                                   \tag{1}
\]

Every value is realized with \(E=N_r+1\). Equivalently the **smallest**
width from which \((N_r=n)\iff(E=n)\) holds for every reading and all
greater widths is

\[
 h(n)=1+\operatorname{median}(n+8,58,n+12)
     =\begin{cases}
       n+13&0\le n\le46,\\
       59&47\le n\le50,\\
       n+9&n\ge51 .
      \end{cases}                                              \tag{2}
\]

For every \(n\), a reading violates the equivalence at width \(h(n)-1\)
with \(N_r=n\) and \(E=n+1\). For the implication \(E=n\Rightarrow N_r=n\)
alone, the sharp threshold is \(h(n-1)\) for \(n\ge1\), and 1 for \(n=0\).

These thresholds concern individual trajectories. Prices can coincide at
a smaller width even when the two classes of readings differ. Section 5
gives sharp diagonal results for minimum mass.

### The complete anomalous boundary

Write \(C(a,b,R)\) for the infinite word with \(R\) letters ending just
before phase \(a\) of \(W\), followed by the permanent word from phase
\(b\). In symbols the bits are \(W_{a+i-R}\) for \(0\le i<R\) and
\(W_{b+i-R}\) thereafter, with subscripts modulo 104. The following
table consists of **all** readings with \(N_r=a(r)<E\) for \(r\ge13\).

| Width | \(a,b\) | Left length | Earliest entry | Entry phase |
|---|---:|---:|---:|---:|
| \(13\le r\le58\) | \(12,27\) | \(r\le R\le58\) | \(R-11\) | 16 |
| \(13\le r\le19\) | \(20,11\) | \(r\le R\le19\) | \(R-11\) | 0 |
| \(r\ge59\) | \(14,0\) | \(R\ge r\) | \(R-7\) | 97 |
| \(59\le r\le63\) | \(50,32\) | \(r\le R\le63\) | \(R-7\) | 25 |

For \(13\le r\le58\) the possible boundary entries are exactly
\(r-11,\ldots,47\). For \(r\ge59\) they are **all** integers at
least \(r-7\). The least mass among these anomalous boundary readings
is 22 in the latter range. It occurs on \(C(14,0,R)\) precisely for
\(R\equiv10,81\bmod104\), so even with exactly 22 initial cells the
entry time is unbounded at the fixed count \(N_r=r-8\). This minimum
is taken **under** \(E>N_r\). It does not assert
\(\mu_r(r-8)=22\).

The proof for individual readings and the classification use no
external search data. In this directory run

~~~sh
python -B diagonal.py --local
python -B diagonal.py --example 59
python -B diagonal.py --target 48
~~~

The first command checks the finite parts of Sections 2–4. The next two
return actual first-black sets for (1) and (2), respectively. Even for
arbitrarily large \(n\), coordinate generation needs fewer than 730
prescribed bits and a fixed number of arithmetic operations on the
input integers.

## 2. Upper bounds on a physical overlap

Take an anomalous reading. Let \(s,j\) be the first and last good starts
strictly before \(E\). All starts below \(s\) and strictly between \(j\)
and \(E\) are bad. Consequently

\[
          N_r\ge s+E-j-1.                                     \tag{3}
\]

If \(j+r\le E\) then \(N_r\ge s+r-1\), already enough. Otherwise
choose a matching phase for the last good window, and continue that
phase formally from \(j\). Let \(T\ge j+r\) be its first disagreement
with the actual reading. Such a disagreement exists by minimality of
\(E\). Put \(R_0=T-j\), \(\ell=T-E\), and denote the two phases at \(T\)
by \(a\) for the formal continuation and \(b\) for the actual tail.
We allow \(T>j+r\) in this argument to avoid assuming phase uniqueness
at short widths.

The phases agree on the \(\ell\) positions immediately before \(T\),
and disagree both at \(T\) and at \(E-1\). Agreement at \(E-1\) would
contradict the minimality of entry. Since the 104 length-20 words are
distinct, \(\ell\le19\). Furthermore \(R_0\ge\ell+1\) and

\[
              N_r\ge s+R_0-\ell-1\ge s+r-\ell-1.                \tag{4}
\]

Thus even a purely symbolic test gives \(s\le N_r-r+20\) in all
cases. The ant's geometry makes the bound sharper.

For each possible \(\ell\), compare the \(104^2\) ordered phase pairs.
The conditions are \(W_a\ne W_b\),
\(W_{a-\ell-1}\ne W_{b-\ell-1}\), and
\(W_{a-i}=W_{b-i}\) for \(1\le i\le\ell\).
The nonzero counts at overlaps at least 7 are

| \(\ell\) | 7 | 8 | 10 | 11 | 12 | 19 |
|---|---:|---:|---:|---:|---:|---:|
| Pairs | 52 | 2 | 6 | 8 | 2 | 2 |

To test a prescribed finite word, start at the origin facing north and
follow its turns. At each repeated site the bit must be opposite to the
preceding read there. A violation excludes every realization of that
word as a contiguous part of an orbit, since the starting pose can be
normalized by a translation and a quarter-turn. When all checks pass,
setting exactly the first-black sites makes the finite word realizable.

Apply the test to the last \(L\) left letters and the first 81 right
letters. Each failure persists for **every** longer left length,
by restricting to this same suffix and the same right letters.
[diagonal.py](diagonal.py) verifies the following finite facts.

* Every pair with \(\ell\ge12\) fails at \(L=\ell+1\).
* Every pair with \(\ell\ge8\) fails at \(L=59\).

Hence \(\ell\le11\) always and \(\ell\le7\) for \(r\ge59\).
Together with (3)–(4) this proves the lower bound in (1).

## 3. Classifying the equality cases

Suppose \(r\ge13\) and \(N_r\) equals the positive bound in (1).
Equality forces \(s=0\), \(R_0=r\) in (4), and the largest allowed
\(\ell\), namely 11 or 7. Every start \(0,\ldots,j\) is good. The **entire left length** is
\(R=T\), hence \(j=R-r\).

For \(13\le r\le58\), testing the last 13 left letters and the first
81 right letters leaves only the ordered pairs \((12,27),(20,11)\).
All 13-letter windows within the whole left word are good because
each lies inside a good \(r\)-window. Extend the known left suffix
one letter backwards. Of the two possible letters keep only those
giving a good first 13-letter word and passing the physical test
through the same 81 right letters. For the first pair the only
extension is the preceding \(W\)-letter until the length is 58, when
neither extension survives. For the second pair the same rule stops
at 19. This requires just \(2(46+7)\) letter tests in
`pair_bound`. It also handles the ambiguous phases possible at
widths below 20.

For \(r\ge59\), the same sieve with 59 left letters leaves \((14,0)\)
and \((50,32)\). Consecutive good windows have at least 20 common
letters, so they lie on one phase progression. The entire left word
is forced. The second pair fails with 64 left letters, leaving lengths
59 through 63. This proves necessity of the four rows.

For the three rows with a finite range of \(R\), `finite_ends`
reconstructs the first-black set from the left word and three right
periods. It verifies the exact entry and the entire tail by the shifted
board criterion in [TINY.md](TINY.md). It evaluates \(N_r\) at each
covered width with a literal factor dictionary. The same first pair at
\(R=12\) gives \(E=1\) and \(N_{12}=0\), also settling every smaller
positive width by monotonicity.

## 4. An unbounded physical splice

In \(C(14,0,R)\), align complete blocks of length 104 at the cut.
When the heading there is north, each full block restores the heading
and translates by \(d=(-2,2)\). For \(f(x,y)=-x+y\), the range over
read positions relative to the block's start is \([-4,6]\) in a
left block and \([0,10]\) in a right block. The change of \(f\)
per block is 4. Same-side blocks separated by at least three block
steps have disjoint footprints. The left block ending at the cut
ranges from \(-8\) to 2 relative to the cut, while the next earlier
one ends its range at \(-2\). The first right block starts at 0 and
the next starts at 4. Thus cross-cut intersections are confined to
the immediately adjacent blocks.

The six-block word with three complete blocks on either side has
consistent repeated reads. This checks every possible pair of
successive reads at one site, including intervening blocks, for the
bi-infinite splice. In the third right block every site new to the
previous two blocks has a white first read. Translation gives the
same fact forever. A finite left suffix can always be taken and its
starting pose normalized. The first-black set is finite and obtained
within the first three right blocks.

The common overlap is exactly seven, with a mismatch at each end,
so \(E=R-7\). Starts through \(R-r\) are good. Each remaining start
\(R-r<i<E\) has \(R-i\) letters in common with the left word and
\(i+r-E\) with the right word. Their sum is \(r+7\), so at least one
overlap has length at least 20. A good phase would then be fixed
by that side and contradict the mismatch at \(R\) or at \(E-1\).
This gives \(N_r=r-8\) throughout the unbounded row.

A prescribed infinite reading uniquely specifies the initial colors of
all visited positions. Its least mass is exactly its number of
first-black sites. For \(R\ge312\), start with a possibly empty
left fragment and at least three full left blocks. Each full left
block with two complete preceding left blocks contributes zero new
black sites, checked in the third complete left block of the
six-block word. No earlier site can meet it. Adding a complete
left block immediately before the cut does not change the first-black
count in the right blocks, since only the last left block can meet
them. The mass is therefore periodic in \(R\) with period 104 beyond
this point. `infinite_end` checks \(59\le R\le415\), proving
periodicity already from 59, the range 22 through 33 and the two
minimizing residues. The \((50,32)\) branch has respective masses
25, 25, 26, 27 and 26.

The same argument yields actual sites in bounded replay time.
For \(R\ge312\) take \(R'=312+(R\bmod104)\) and replay
\(C(14,0,R')\) through three right periods from the standard initial
pose. Let \(d'\) be the physical drift in these coordinates. Keep every
first-black site before the cut, and move each first-black site after
the cut by \(((R-R')/104)d'\). All removed interior blocks had zero
new black sites. The relative collision pattern at the cut is
unchanged because only the final left block meets the right word.
Thus the resulting sites give the full reading at the original \(R\).
The checker compares this construction with direct replay for each
residue at \(416\le R\le519\).

This completes (1) and the boundary classification. For (2), \(h(n)\)
is the first \(r\) with \(a(r)>n\), which rules out an anomaly with
\(N_r=n\) or \(E=n\). At \(r=h(n)-1\), take \(R=r\) in the first
or third construction when \(n\le46\) or \(n\ge51\). For \(47\le n\le50\),
prepend \(0^{n-47}1\) to \(C(12,27,58)\). The checker verifies each
of these four cases has \(N_{58}=n\) and \(E=n+1\). Shifting the
target by one proves the stated one-way threshold.

## 5. Minimum mass stabilizes sooner

**Theorem.** For \(n\ge0,\ r\ge5\) the following uniform thresholds
are both sharp.

\[
\begin{aligned}
   \mu_r(n)&=\lambda(n) &&\text{when }r\ge n+12,\\
   \mu_r(n)&=\lambda(n) &&\text{when }n\ge211,\quad r\ge n-155 .
\end{aligned}                                                  \tag{5}
\]

The second statement has an exceptional pair immediately outside it,

\[
       n=212,\qquad r=56,\qquad
       \mu_{56}(212)=2<3=\lambda(212).
\]

The small-target prices and the following finite tests are in
[TINY.md](TINY.md) and [diagonal.py](diagonal.py). The large-target
proof uses the independent [entry spectrum](../../spectrum/SPECTRUM.md)
for two facts. First, \(\lambda(n)\le2\) for all \(n\ge955\).
Second, on \(211\le n\le954\), there are 16 one-site, 578 two-site
and 150 three-site minima, with \(\lambda(212)=3\).
The diagonal check reads the 955-line reference table and only the
three-site seed file from that computation. It rechecks the needed
three-site witnesses on the actual infinite path.

### A short prefix suffices to exclude cheaper competitors

Assume \(n\ge211,\ r\ge n-155\). In an anomaly with either
\(N_r=n\) or \(E=n\) we have \(N_r\le n\). By (3)–(4) even the
weaker symbolic bound implies a good width-\(r\) start by time
\(n-r+20\le175\). In particular some length-56 word is good by
that start. Search from the origin, branching on the first read at
each new site with mass cap 2 and forcing alternating reads on
revisits. Stop at the first good length-56 word with start at most
175 or after 231 reads.

There are 269,661 nodes, including exactly eight first hits. Each
has spent the entire two-cell budget, so no free unseen site remains.
The full infinite continuation is determined. The table lists the
first width-56 start \(t\), the certified permanent entry and phase,
and the longest good length \(L\) at any start strictly before entry.

| Black sites | \(t\) | \(E\) | Phase | \(L\) |
|---|---:|---:|---:|---:|
| \((1,-2),(1,1)\) | 7 | 372 | 0 | 56 |
| \((0,1),(1,1)\) | 84 | 276 | 99 | 99 |
| \((-1,0),(-2,1)\) | 102 | 197 | 102 | 76 |
| \((-2,-1),(-3,-1)\) | 126 | 1005 | 24 | 58 |
| \((-1,0),(2,-3)\) | 135 | 1682 | 0 | 77 |
| \((1,-1),(-2,0)\) | 144 | 4090 | 0 | 99 |
| \((1,3),(0,2)\) | 149 | 525 | 103 | 78 |
| \((-1,-3),(1,-3)\) | 162 | 162 | 0 | 41 |

For each row `sparse` checks entry by a translated-board certificate
and computes every \(N_r\) through width 230. The equality
\(N_{230}=E\) proves equality for every larger width. In the
range \(56\le r\le230\) every anomaly with \(n\in\{N_r,E\}\)
and \(n\ge211\) satisfies \(n-r\ge156\). Equality occurs just at
the indicated exceptional pair in the table calculation, with
\(E=276\) and \(N_{56}=212\). No one-cell reading can give that
count. Indeed \(E=212\) needs three cells, and in the anomalous
case the same width-56 prefix test would require two.

This proves equality of the two classes \(E=n\) and \(N_r=n\)
**among readings of mass at most two** in the required range.
In particular no cheaper witness than \(\lambda(n)\le3\)
exists. If \(\lambda(n)\le2\), an optimal entry witness works as
well. In each of the 150 cases with \(\lambda(n)=3\) the indicated
three-cell entry witness has no good length-\((n-155)\) window
strictly before entry. Thus it attains \(N_r=n\) for that width
and every larger one. This proves the second line of (5).

For a simpler proof over a smaller range, when \(r\ge n-111\)
we have \(r\ge100\). The stronger physical overlap bound in (4)
forces \(s\le n-r+8\le119\). A direct three-cell search for a good
100-letter word by that start visits 4,839,095 nodes and finds none.
Thus the equivalence already holds on every reading of mass at most
three in that range, without checking any continuations of prefix
hits. The same pure prefix exclusion cannot replace 111 by 112.
A good 99-letter word occurs at 79 for
\(\{(-1,0),(-2,1),(2,-3)\}\) with \(E=182\). This describes a
limitation of the prefix criterion itself. Run `--prefix` to include
this optional calculation.

### The cost of the small exceptions

For \(0\le n\le210\), the middle table proves
\(\lambda(n)=\mu_{n+20}(n)\) by Section 1. Comparing the remaining
finite entries shows that the least value of \(n-r\) with
\(\mu_r(n)\ne\lambda(n)\) is \(-11\), at \(n=2,r=13\).
There \(\mu=11,\lambda=13\). Combining with the large-target result
gives the first line of (5), including sharpness.

One can also read off a two-parameter consequence. Let \(D\le155\)
be an integer. Find the least \(q\ge5\) such that all \(n\ge0\)
satisfy \(\mu_r(n)=\lambda(n)\) whenever \(r\ge\max(q,n-D)\).
For \(D<-11\) the answer is 5. Thereafter the following table gives
the changes, with each row valid until just before the next change.
A pair in the last four columns proves sharpness of each cutoff.

| First \(D\) | \(q\) | \(n\) | \(r\) | \(\mu_r(n)\) | \(\lambda(n)\) |
|---:|---:|---:|---:|---:|---:|
| −11 | 14 | 2 | 13 | 11 | 13 |
| −10 | 17 | 6 | 16 | 12 | 13 |
| −9 | 20 | 10 | 19 | 11 | 12 |
| −7 | 39 | 31 | 38 | 10 | 11 |
| 18 | 40 | 57 | 39 | 6 | 7 |
| 67 | 56 | 122 | 55 | 4 | 5 |
| 68 | 57 | 124 | 56 | 5 | 4 |
| 82 | 99 | 180 | 98 | 3 | 4 |

Indeed the large-target theorem removes every \(n\ge211\). The small
table has exactly 5,253 unequal pairs at \(r\ge5\). For the given
\(D\), take the largest width among those with \(n-r\le D\), increase
it by one and impose the floor 5. This proves both necessity and
sufficiency through \(D=155\). No claim about the least \(q\) for
larger \(D\) follows from this enumeration.
