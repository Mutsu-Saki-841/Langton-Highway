# Exact totals at small targets, uniformly in the window length

## Result

Place the head at the origin facing north. A white read is 0 and turns right.
A black read is 1 and turns left. Each step flips the cell and then moves.
Use zero-based time and the cyclic word

~~~text
1011000011011000011000011010000101111000010010000111
1010000100001111010000101100111100110000110010110110
~~~

Concatenate the lines to obtain \(W\). A length-\(r\) window is bad when it
does not occur cyclically in \(W\). Let \(N_r\) count bad starting positions
on the entire forward orbit, and \(E\) be the first time from which the
reading sequence permanently follows a phase of \(W\). The mass is the
initial number of black cells. Write

\[
\begin{aligned}
\mu_r(n)&=\min\{m:E<\infty,\ N_r=n,\ \text{initial mass }m\},\\
\lambda(n)&=\min\{m:E=n,\ \text{initial mass }m\},\\
U(n)&=\max_{r\ge5}\mu_r(n).
\end{aligned}
\]

The initial set in the last line may depend on the window length. The
following computations apply to **every** \(0\le n\le210\).

**Pointwise theorem.** The difference \(U(n)-\lambda(n)\) is 0 or 1. It
equals 1 exactly at the following 72 targets, grouped by \(\lambda(n)\).

| Entry minimum | Targets |
|---|---|
| 2 | 162, 197 |
| 3 | 126, 142, 150, 158, 161, 163, 164, 166, 167, 168, 170, 172, 173, 174, 175, 176, 177, 178, 179, 182, 187, 191, 192, 193, 194, 198, 199 |
| 4 | 67, 70, 71, 72, 80, 83, 85, 86, 87, 90, 100, 101, 102, 106, 108, 110, 111, 113, 114, 115, 117, 118, 121, 123, 124, 125, 127, 130, 131, 132 |
| 5 | 62, 63, 64, 65, 66, 68, 69, 73, 75, 77, 78 |
| 10 | 20 |
| 11 | 11 |

[pointwise.txt](pointwise.txt) lists \(n,\lambda(n),U(n),r_*\), where
\(\mu_{r_*}(n)=U(n)\). The only external result used for this theorem is
the entry minimum at each of these 211 targets, from the
[entry spectrum](../../spectrum/SPECTRUM.md) and its
[verified table](../../spectrum/table.txt). In particular, there is no
assumption that every finite initial state eventually enters the highway.

**Finite threshold theorem.** For each mass cap \(m\), the second row
below is the least \(a\in[0,210]\) for which every \(a\le n\le210\) has a
witness at every \(r\ge5\). The third row gives the corresponding entry
threshold. Extending the first assertion to all \(n\ge a\) requires
separate coverage of \(n\ge211\).

| \(m\) | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All window lengths through target 210 | 137 | **79** | 58 | 47 | 40 | 36 | 32 | 14 | 7 | 0 |
| Exact entry | 137 | **62** | 58 | 47 | 40 | 36 | 32 | 14 | 7 | 0 |

The lower witnesses at the preceding targets are \(r=n+21\) for
\(n=136,57,46,39,35,31,13,6\), respectively, and \(r=39\) at \(n=78\).
For cap 13 the left endpoint is already zero. For cap 5 the full set of
obstructions **within \(62\le n\le210\)** consists of just 36 pairs. Each
has \(\mu_r(n)=6\).

| \(n\) | All obstructing \(r\) |
|---|---|
| 62 | 25, 26, 28 |
| 63 | 26, 27, 29, 36, 38, 39 |
| 64 | 27, 28, 30 |
| 65 | 28, 29, 31 |
| 66 | 29, 30, 32 |
| 68 | 29, 31, 32, 34 |
| 69 | 30, 32, 33, 35 |
| 73 | 30, 34, 36, 37, 39 |
| 75 | 32 |
| 77 | 34 |
| 78 | 35, 38, 39 |

For example \(E=78\) is attainable with five cells. At \(r=39\) the
same target 78 first becomes attainable at six cells. For the longer
window \(r=99\) a five-cell solution works again. This is a genuine
intermediate-length obstruction.

## Upper certificates

The 104 cyclic factors of length 20 are distinct, checked directly.
Consequently if \(r>n+20\), then \(N_r=n\) is equivalent to \(E=n\).
Indeed, a good window at \(i\) followed by a first phase disagreement at
\(t\ge i+r\) forces bad windows at every start from \(t-r+1\) through
\(t-20\). Each such window contains 20 matching bits and the disagreement.
Their number is \(r-20>n\). If \(N_r=n\), the first good window therefore
begins a permanent tail and its start is \(n\). Conversely, if \(E=n\),
a good window beginning earlier would share at least 20 bits with that
tail and extend it backwards, contradicting minimality. This also proves
\(U(n)\ge\lambda(n)\).

The upper certificate uses [seeds.txt](seeds.txt), with rows
\(E,p,m,x_1,y_1,\ldots,x_m,y_m\), and [runs.txt](runs.txt), with rows
\(n,r_0,i_0,r_1,i_1,\ldots\). Read row numbers \(i_j\) from zero.
Select the last \(r_j\le r\), starting at \(r_0=5\). The last interval
is unbounded. Phase \(p\) means the reading at \(E\) is \(W[p]\).
The 1,158 seeds and 6,451 intervals cover 25,531 finite cases
\(5\le r\le n+20\) and 211 unbounded ranges. The last interval always
uses a minimum entry seed. The stronger short-window results are in
[RECTANGLE.md](RECTANGLE.md).

Here is the induction used by [verify.py](verify.py). Simulate through
time \(E+104\) and confirm a period at phase \(p\), the same heading and
a displacement \(d=(\pm2,\pm2)\). Let \(A,B\) be the black sets at its
start and end and \(P\) the cells read in the period. Check

\[
(B\triangle(A+d))\ \cap\ \bigcup_{j\ge1}(P+jd)=\varnothing.
\]

The next period now agrees with the translate of the first. At successive
periods the discrepancy between the new board and the translated preceding
board stays fixed in absolute coordinates, since the two lists of flips
are translates. It never meets a future period, proving the whole tail
inductively. If \(E>0\), the preceding bit differs from \(W[p-1]\)
cyclically. Uniqueness of the phase on an infinite overlap proves the
entry is earliest. Every listed black cell is read.

For the infinite set test, two lattice points are separated by an integer
multiple of \(d\) just when their determinants against \(d\) and their
\(x\)-coordinates modulo two agree. The dot product with \(d\) increases
by 8 per period. On each such line one minimum dot product in \(P\)
therefore suffices.

Finally, for each start before entry the checker finds its longest good
prefix through length 231 by binary search in the cyclic factor sets.
The resulting counts verify each finite selection, and at \(r=n+21\)
both \(N_r=n\) and \(E=n\). The maximum selected mass over all lengths
is \(\lambda(n)\) or \(\lambda(n)+1\) as stated above. This proves all
upper claims independently of the search that found the seeds.

## Exhaustive lower certificates

For each row in the first table [lower.py](lower.py) assigns one
obstructing length to each target, or all 36 lengths with multiplicities
by target in the mass-five row. To reject a group of pairs \((n,r)\)
at cap \(m\), write \(r_0\) for the minimum requested length and \(b\)
for the maximum target. Since each bad window remains bad at its start
under every extension, a candidate must have \(N_{r_0}\le b\).

Generate every length-600 trajectory prefix using at most \(m\) black
first reads and at most \(b\) completed bad windows of length \(r_0\).
At a first visit the two colors are the only choices and black costs one
unit. On a repeat the next color is forced. This covers initial sets
anywhere in the plane, since initial cells still unseen are left
unassigned. The search never restricts the final entry time.

| Group | \(m\) | \(r_0\) | \(b\) | Prefix nodes | Leaves | Later over cap | One spare |
|---|---:|---:|---:|---:|---:|---:|---:|
| u2 | 2 | 41 | 197 | 290,579 | 3 | 0 | 0 |
| u3 | 3 | 28 | 199 | 8,078,432 | 405 | 81 | 12 |
| u4 | 4 | 27 | 132 | 36,897,380 | 145 | 14 | 7 |
| u5 | 5 | 25 | 78 | 58,437,388 | 76 | 1 | 9 |
| u10 | 10 | 19 | 20 | 80,097,351 | 4 | 0 | 0 |
| u11 | 11 | 19 | 11 | 8,662,740 | 3 | 0 | 0 |
| six4 | 4 | 6 | 1 | 824,366 | 0 | 0 | 0 |
| six3 | 3 | 6 | 2 | 287,083 | 0 | 0 | 0 |
| six2 | 2 | 6 | 10 | 313,675 | 2 | 0 | 0 |

The last three groups also prove the small six-letter minima below.
The two enumerators implement independent calculations.
[bound.cpp](bound.cpp) uses Cartesian coordinates, the next color and
exact integer suffix lookups. [independent.cpp](independent.cpp) uses
diagonal coordinates, the last read and an automaton tracking the longest
cyclic suffix up to the requested length. Each next suffix follows by
appending one bit and deleting leading letters until a cyclic factor
remains. The empty word is always allowed. Both traversals produce the
same 638 leaves over 193,888,994 prefix nodes. Their opposite orders
of visiting the two branches are immaterial.

At a leaf with all mass assigned, the continuation is deterministic.
Either the \(r_0\) price exceeds \(b\) at a checked finite time, or the
same permanent-tail test as above certifies its exact profile and excludes
all requested pairs. The latest excess in these groups occurs at length
715. The program fails if a leaf remains undecided.

The remaining 28 leaves have exactly one spare unit. The base board,
containing only the black first reads of the prefix, has a certified
entry \(E\le301\). Its prices exclude all requested pairs. Every old
failure at a requested length is completely observed by time 600. A spare
cell that changes the reading must first be hit at some \(t\ge600\)
where the base board reads white. We next justify a finite test for all
such times.

### A delayed first change

Take a representative \(t\in[600,704)\) for each residue modulo 104.
A time already visiting a cell read in the preceding 104 steps cannot
be a first hit at any later copy, because the entire preceding period
translates. Excluding these times and black readings leaves 22 cases
per base board. Testing a hypothetical flip at a remaining representative
is safe even if a still older visit would prevent an actual first hit there.

Let \(A_j\) be the base black set at time \(t+104j\), let \(d\) be the
period displacement, and put \(D=A_1\triangle(A_0+d)\).
The period flips on consecutive copies are translates. Hence

\[
A_{j+1}\triangle(A_j+d)=D,\qquad
A_j\triangle(A_0+jd)\subseteq\bigcup_{h=0}^{j-1}(D+hd).
\]

At the representative put a black cell at the head just before its
read and simulate 140 steps. Let \(F\) be the resulting read cells.
Directly check \(D\cap\bigcup_{k\ge1}(F+kd)=\varnothing\) by the same
line test as above. It follows that the changed segment at a first hit
delayed by \(j\) periods has the identical readings. Indeed the two
starting boards agree on \(F+jd\) after translation and addition of the
same translated cell. There is no remaining free cell. This argument
also applies to an infinite changed footprint when the displayed
disjointness is certified for the full set.

Use the 24 standard letters before the hit and count failed length-25
windows ending in the changed 140 reads. The minimum is 46 across all
616 tests. These starts begin after entry, so they are disjoint from
old failures. Each is also bad at every requested length in these three
groups. The maximum possible slack \(n-N_r(\text{base})\) is respectively
38, 11 and 13 for u3, u4 and u5. Thus a changed trajectory cannot attain
a requested total. This completes the exclusions without an upper bound
on a spare site's first-contact time.

[leaves.txt](leaves.txt) gives each group, internal price, mass already
used, black sites in discovery order and four final fields \(e,p,s,a\).
Nonnegative \(e\) and \(p\) are the exact base entry and phase. A negative
\(e\) is the negative of the first observed prefix length over budget,
with three trailing values of \(-1\). With one spare, \(s\) is the largest
slack and \(a\) the minimum new price. Otherwise both fields are \(-1\).

### Six-letter check requiring no entry-spectrum result

For \(n=0,\ldots,10\) the exact minimum masses at length 6 are

~~~text
5 5 4 3 3 2 3 3 3 3 3
~~~

The three six-letter rows above alone give the lower bounds. At cap 4
and price at most 1, or cap 3 and price at most 2, there are no leaves.
At cap 2 and price at most 10 the only leaves have two used sites.
They are \(\{(-1,0),(-2,1)\}\) with entry 197 and phase 102 and
\(\{(0,1),(1,1)\}\) with entry 276 and phase 99. Both give exactly 5.
Thus neither a smaller price nor a lower mass at price 5 has been missed.
[RECTANGLE.md](RECTANGLE.md) independently repeats these exclusions with
a different horizon.

## Query and reproduction

Use Python 3.10 or later and C++17 from this directory. The query
depends only on the local text files. The returned mass is minimum for
\(5\le r\le10\), for \(r>n+20\) and at the critical length returned by
`uniform`. At other lengths it is an upper witness of mass at most
\(U(n)\). The `budget` function supplies the simpler entry-threshold
guarantee with the 36 exceptions.

~~~text
python -B lookup.py 39 78
{"r": 39, "n": 78, "sites": [[-3, -5], [-1, -3], [0, -2], [0, -1], [0, 0], [1, -1]], "entry": 78, "mass": 6, "phase": 0}
python -B lookup.py 1000000 78
{"r": 1000000, "n": 78, "sites": [[-5, -5], [-4, -1], [-3, -3], [-2, -2], [-2, 0]], "entry": 78, "mass": 5, "phase": 0}
python -B -c "from lookup import uniform; print(uniform(78))"
{'n': 78, 'entry_minimum': 5, 'minimum': 6, 'critical_window': 39}
~~~

~~~sh
python -B verify.py
c++ -O3 -std=c++17 bound.cpp -o bound
c++ -O3 -std=c++17 independent.cpp -o independent
python -B lower.py --binary ./bound --second ./independent
python -B rectangle.py --binary ./bound --second ./independent
~~~

On Windows supply the corresponding `.exe` paths. Invoking the last
two checks without a binary only replays the saved leaves, omitting the
exhaustive prefix step. The optional `--write` with a binary regenerates
the certificate files. [checks.txt](checks.txt) records a full replay.

The optional search below reproduces the upper bank. Its C++ program
collects candidates by varying a bound on \(E\) with the mass cap, with
a seven-read lookahead. The Python program also uses the extra listed
seeds, [price bins](../price-bins.txt.gz) and the entry query from
[the spectrum directory](../../spectrum/query.py). It compresses the
candidates in a fixed order. Any omissions in discovery could affect
search efficiency only. Every final upper witness is proved separately.

~~~sh
c++ -O3 -std=c++17 collect.cpp -o collect
./collect 330 185 100 73 58 49 40 31 20 16 > pool.txt
python -B make.py pool.txt
~~~

Use ASCII redirection such as `| Set-Content -Encoding ascii pool.txt`
in Windows PowerShell. With `--write` the last command replaces the two
bank files. Without that option it compares the regenerated bytes.

