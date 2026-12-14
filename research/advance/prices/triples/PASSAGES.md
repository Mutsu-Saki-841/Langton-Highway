# Shortest histories of twenty aligned periodic passages

This note gives two physical obstructions to repeating a prescribed turn
word. The first applies to an arbitrary board with finitely many black
cells. The second concerns a sequence of passages along the same
diagonal. It has both an infinite periodic formulation and a quantitative
form on finite strips.

All words, first visits and coordinate conventions agree with
[WAVES.md](WAVES.md). The twenty distinguished words are the primitive
nonstandard words of [waves.dat](waves.dat). Each is identified by
its length \(p\) and written starting with its lexicographically least
cyclic rotation, with \(0<1\). A phase is a zero-based index in that
rotation. The extra comparison words of lengths 104, 116 and 2752
are defined below. No priority is asserted for period lengths.

## Results

* **Startup cost.** For a fixed word of length \(p\), allow its starting
  phase to vary. For each phase take the least initial black mass that
  produces exactly the requested prefix of \(np\) turns, consisting of
  \(n\) periods. Subsequent readings are unrestricted. For every \(n\ge1\)
  these minima fill the integer interval
  \[
    [n\chi+\beta,\ n\chi+\gamma_{\min(n,2)}].
  \]
  The constants in Table 1 are exact. All twenty distinguished words
  have \(\chi>0\). Consequently no finite seed can repeat any of these
  words permanently, even after an arbitrary finite transient.
* **Shortest histories.** Start on white. A distinguished passage
  uses a complete doubly infinite periodic path, as a local input and
  output rule on a diagonal strip. Count this as one passage regardless
  of its spatial period. Initial and intervening changes to the color
  field are free if invariant under some shift \((h,h)\) with
  \(3\nmid h\). Every target has a unique shortest list of distinguished
  passages and unique positions of the previous ones relative to the
  target, modulo their own spatial periods. These are in Table 2.
  The numbers of targets requiring one through four passages are
  **1, 10, 7 and 2**. The same answers hold if the only permitted
  free moves are actual aligned standard passages. The same answers
  therefore also hold if aligned copies of the 116- and 2752-step
  comparison passages are permitted.
* **Finite obstruction.** For a shorter history or any different
  history of the same length, including wrong relative positions,
  there is a diagonal line with at least one exceptional site per
  360 consecutive axial positions if the other passages are all
  among the three comparison types. A version for general free
  backgrounds is proved below.

The second result allows any number of aligned comparison passages.
It does not bound arbitrary nonperiodic interactions across the strip,
or arbitrary passages outside the specified collection whose spatial
period has a factor of three. The lower bound concerns a history up to
and including the target. Later interactions do not count.

### Table 1. Period data and startup mass

Here \(m\) is one coordinate of the normalized drift \((m,m)\),
\(d\) is the period condition on an input field, \(\chi\) counts
required black input classes and \(\psi\) counts black output classes
on the touched region. The rows 104, 116 and 2752 are comparisons.

| \(p\) | \(m\) | \(d\) | \(\chi\) | \(\psi\) | \(\beta\) | \(\gamma_1\) | \(\gamma_2\) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 104 | 2 | 1 | 0 | 12 | 11 | 22 | 22 |
| 116 | 2 | 2 | 7 | 19 | 5 | 14 | 14 |
| 532 | 12 | 12 | 67 | 91 | 0 | 29 | 29 |
| 1204 | 36 | 12 | 246 | 266 | 0 | 42 | 42 |
| 1516 | 36 | 36 | 263 | 315 | 0 | 55 | 55 |
| 1624 | 24 | 24 | 225 | 257 | 0 | 50 | 50 |
| 1780 | 12 | 2 | 130 | 210 | 18 | 102 | 102 |
| 2324 | 36 | 12 | 306 | 386 | 4 | 115 | 115 |
| 2508 | 36 | 12 | 336 | 432 | 4 | 115 | 115 |
| 2524 | 36 | 12 | 337 | 433 | 4 | 115 | 115 |
| 2752 | 20 | 2 | 254 | 414 | 2 | 87 | 87 |
| 3032 | 36 | 36 | 442 | 538 | 0 | 81 | 81 |
| 3276 | 36 | 12 | 379 | 495 | 0 | 120 | 120 |
| 3596 | 24 | 12 | 353 | 505 | 74 | 247 | 251 |
| 4144 | 36 | 12 | 432 | 560 | 0 | 145 | 145 |
| 5060 | 24 | 12 | 409 | 673 | 92 | 284 | 299 |
| 5212 | 72 | 36 | 712 | 888 | 0 | 112 | 112 |
| 5428 | 72 | 36 | 742 | 934 | 0 | 112 | 112 |
| 5432 | 72 | 36 | 757 | 929 | 0 | 112 | 112 |
| 5492 | 72 | 36 | 759 | 947 | 0 | 112 | 112 |
| 5664 | 36 | 36 | 686 | 802 | 82 | 236 | 238 |
| 13692 | 72 | 36 | 1310 | 1794 | 39 | 441 | 441 |
| 21456 | 120 | 12 | 1903 | 2651 | 4 | 360 | 360 |

### Table 2. The unique shortest histories and positions

A row gives every preceding distinguished passage in chronological
order, each expressed directly in the frame of the final target.
A tuple \((p,s,a,c)\) means that the target point with coordinates
\((l,x)=(x-y,x)\) is tested at the source coordinates
\((sl+a,sx+c)\), with \(s=\pm1\) and the second coordinate taken
modulo the source drift \(m_p\). Frames use a rotation to drift
\((m,m)\) and put canonical phase zero at the origin. The two signs
correspond to the same and opposite directions. The target itself
is one additional passage.

| Target | All preceding distinguished passages |
|---:|---|
| 1780 | none |
| 532 | (1780,−,−49,8) |
| 1204 | (1780,−,−35,1) |
| 2324, 2508, 2524 | (1780,−,−25,9) |
| 3276 | (1780,−,−14,2) |
| 3596 | (1780,−,−35,11) |
| 4144 | (1780,−,−46,0) |
| 5060 | (1780,−,−6,6) |
| 21456 | (1780,−,−47,4) |
| 1624 | (1780,+,8,3), (5060,−,−14,3) |
| 3032 | (1780,+,−35,1), (1204,−,0,12) |
| 5212, 5428, 5432, 5492 | (1780,−,−35,8), (2324,+,10,25) |
| 13692 | (1780,+,−3,1), (2324,−,−22,8) |
| 1516 | (1780,−,−26,6), (1204,+,−9,31), (3032,−,9,17) |
| 5664 | (1780,−,−23,2), (1204,+,−12,35), (3032,−,12,13) |

## 1. The geometric data of one period

Write \(u_0,\ldots,u_{p-1}\) for a canonical turn word, and \(z_j\)
for its read sites. Rotate by a quarter-turn multiple so that
\(z_p-z_0=D=(m,m)\). The heading is restored. Extend the path by
\(z_{j+p}=z_j+D\) in both directions. Write \(l=x-y\), and represent
sites modulo \(D\) by \((l,x\bmod m)\). If the site at time \(j\)
has \(x=qm+b\), \(0\le b<m\), put \(j-qp\) on the list for
\((l,b)\). Sorting each list now gives the exact chronological
visits to that representative. All translates have identical lists
up to a time shift. The listed letters alternate on every list.

On the touched set let \(A\) be the first letter, \(C\) the complement
of the last, and \(T=A\oplus C\), the parity of the number of visits.
Extend \(T\) by zero outside the touched set. Thus a whole periodic
passage is possible precisely when the incoming colors agree with
\(A\) where it is defined. Its effect on the whole field is XOR with
\(T\). This description uses finite visit lists at each cell. It does
not require the ant to start a physical walk at time minus infinity.

The sums of \(A,C\) in one quotient are \(\chi,\psi\). As a check,
\(\psi-\chi=\#0-\#1\) in the period. The touched region admits an
input with axial period \(h\) precisely when \(A\) agrees on each
line \(l\) at residues equal modulo \(\gcd(m,h)\). Necessity follows
by choosing a translate by a multiple of \(m\) to make the two points
congruent modulo \(h\). Sufficiency follows by extending on the
remaining residue classes arbitrarily. Among the divisors of \(m\),
the accepted divisors in each row are exactly the multiples of the
listed \(d\), a finite check. Thus the condition is \(d\mid h\).

## 2. Exact finite startup

For a finite segment consistent with alternation the least initial
mass is the number of sites first read black. Set exactly these black
and leave all other cells white. For a black letter residue \(j\)
let \(D_j\) be the time since the preceding visit to that cell in
the doubly infinite path, or infinity when there is none. This
depends only on \(j\bmod p\). There are \(\chi\) infinite values.
For \(n\) periods starting at phase \(i\), a black visit at offset
\(r=(j-i)\bmod p+kp\), with the remainder taken before adding \(kp\),
is the first visit in the segment precisely when \(r<D_j\).
For finite \(D_j=qp+s\), \(0\le s<p\), the number of such offsets is
\[
 \min(n,q)+\mathbf1_{\{n>q\}}\mathbf1_{\{(j-i)\bmod p<s\}} .
\]
Add these terms to \(n\chi\). The finite lists give \(D_j\le2p\)
for every finite gap to a black visit in all 23 words. Hence the
remainder stabilizes at \(n=2\). Computing its minimum and maximum
at \(n=1,2\) gives Table 1. The minima agree in those two cases.

No intermediate integer is skipped. Moving the start forward by one
drops a letter of color \(b\) and appends one of the same color at
a different site. For \(b=0\) the cost increases by zero or one
according as the dropped site appears again or not. For \(b=1\)
the dropped site loses a unit, and appending a first visit may
restore that unit. Thus the change in the cost has magnitude at
most one.

The same lower bounds apply to any occurrence within a longer
trajectory, measured at the beginning of the occurrence. For example
the 21,456-step word requires at least \(1903n+4\) black cells then.
A hypothetical periodic tail would require unbounded mass at its own
fixed starting time. Any finite initial board still has finite mass
at every finite time.

## 3. Eliminating the free field

Throughout a history, passages have parallel drift up to reversal.
Allow arbitrary free XOR operations whose individual positive axial
periods are coprime to three. The sum of finitely many such changes
has a period coprime to three. The distinguished toggles have periods
dividing 360. For a candidate target with all earlier placements
specified, form the partial function
\[
 R=A_{\rm target}\ \oplus\ \bigoplus_{\rm earlier} T_j
\]
on its own touched classes, lifting all terms to period 360.
Every earlier toggle is evaluated at its proposed orientation and
translation. The required equality is that \(R\) be constant along
each line on each observed residue class modulo 40. Indeed the
gcd of 360 with any free period divides 40. Conversely a successful
test extends to a period-40 field. At each stage a new free operation
can replace the previous cumulative free field by the required one,
so simultaneous success at all stages is sufficient in this enlarged
model.

If a source with period dividing 120 is left unspecified one may use
the weaker necessary modulus 120. More generally, for calculations
on any common period \(N\) of the explicit terms, the equality tests
for modulus \(b\) are performed modulo \(\gcd(N,b)\). A given cell
residue can correspond to several lifted residues, as required by
the gcd criterion in Section 1.

### A finite calculation

For each tested modulus and target choose all consecutive pairs of
observed \(x\) residues in each required equality class. Record their
bitwise differences over \(\mathbb F_2\). The resulting vector is
linear in a field restricted to the observed set. Calculate it first
on the target input \(A\), then on every allowed placement of a source
toggle \(T\). For source and target transverse supports contained in
\([u,v]\) and \([l,r]\), respectively, it suffices to test both signs,
\(0\le c<m_{\rm source}\), and
\[
 u-\max(sl,sr)\le a\le v-\min(sl,sr).
\]
All shifts outside this range have vector zero. Include the zero vector.
For one source compare its vector to the target vector. For two, save
all placements of the first keyed by their vectors and look up the
target vector XOR the second vector. This enumerates every success,
including any equal vectors arising in different placements.

### Exhaustion by depth

Write \(U=1780\). The following are exclusions. The upper certificates
are supplied in the next section.

1. The only \(d\) in the twenty rows dividing 40 is that of \(U\).
   Thus every nonempty history starts with \(U\).
2. After \(U\) the period available to the target is bounded in the
   gcd test by 120. This leaves the ten rows with \(d=12\) and
   the row 1624 with \(d=24\), besides \(U\) itself. The one-source
   test with \(U\) modulo 40 gives exactly the ten second-stage
   positions in Table 2 and none for 1624.
3. At depth three test 1624 against \(U\) and each possible second
   passage, allowing another \(U\). The two-source test modulo 40
   gives only the indicated pair with 5060. All other remaining
   targets have \(d=36\). At least one previous drift must be
   divisible by nine. The possible second passages with this
   property are
   \[
    J=\{1204,2324,2508,2524,3276,4144\}.
   \]
   Test a single source from \(J\) with the preceding \(U\) absorbed
   into modulus 120. The unique surviving immediate predecessors
   are 1204 for 3032 and 2324 for 5212, 5428, 5432, 5492 and 13692.
   Every position is unique. Composing with the earlier forced
   placement fixes \(U\). For 1516 and 5664 no placement survives.
4. For those last two targets, the set of possible sources before
   depth four with drift divisible by nine is
   \[
    K=J\cup\{3032,5212,5428,5432,5492,13692\}.
   \]
   With no such source the demand 36 fails. With just one, the
   one-source test from \(K\) modulo 120 fails. With two, one must
   lie in \(J\) as the second passage, the other in \(K\) as the
   third. Test every pair modulo 120. For each target the only
   unordered pair with matching vectors consists of 1204 and 3032,
   each with the unique position in Table 2. Only 1204 of these
   belongs to \(J\). The forced position of \(U\) follows again from
   the second-stage placement.

For example, in the coordinates of target 1516 the 1204 input is
located at \((l-9,x+31)\). Mapping onward to \(U\) gives
\((-l-26,-x+6)\) modulo 12 in the second coordinate. These are the
first two tuples in the penultimate row of Table 2.

## 4. Why the upper histories occur physically

For each row of [waves.dat](waves.dat), consider the representative
strip \(c\le H<c+w\) of [WAVES.md](WAVES.md). It is white initially,
and before the final standard tail it is touched only in the marked
crossings. For a cell of the strip, extending any marked crossing
by its periodic word at both ends adds no more visits to the cell.
The extrapolated earlier repeats lie entirely on the starting side
and the later ones on the finishing side. This follows from the
first and last whole repeats and the height displacement of exactly
one strip width. The rule of Section 1 therefore gives the complete
visit list there. A period of the strip is a common multiple of all
the axial drifts. Translating its representatives shows that the
sequence of complete passage rules is admissible starting on white,
already using only standard passages between the distinguished ones.

Each target occurs at the end of some prefix of the marked crossings.
Discard later crossings in this local argument. In particular 2324
and 5060 are available as prefixes of longer rows. For the certified
finite ant trajectories retain the entire trace. Each distinguished
run can be made arbitrarily long by the same translation construction.
The actual positions agree with all tuples in Table 2. In a second
check the C++ program directly applies the complete passage rules to
the initially white cylinder of period 360, independent of the strip
boundaries.

## 5. How much a forbidden finite history must change

Consider finite central portions of the same aligned passages. On each
required diagonal line \(l\), assume that within an axial interval
of length \(B\) the passages supply their full visit lists, except
at an exceptional set of sites. Also include in this set all sites
where the actual cumulative free changes differ from a claimed free
periodic field or the initial color is an additional mark. A finite
passage supplies full visit lists on an interior interval whenever
its missing earlier and later periodic extensions do not intersect
that interval. No monotonicity of the path inside the interval is
required.

A forbidden order or placement fails the modulo-40 test at some stage.
There are then two observed residues \(x_1,x_2\) modulo 360 on one
line with the same residue modulo 40 and different required free bits.
Let \(h\) be an axial period coprime to three of the cumulative free
field at that stage. Put \(g=\gcd(360,h)\) and \(Q=\operatorname{lcm}(360,h)\).
For each residue modulo \(h\) congruent to \(x_1\bmod g\), every
interval of length \(Q\) contains one point of each of the two
specified residues modulo 360 in that free residue class. This is
the Chinese remainder theorem. The free bits at those two points
are equal, so one must be exceptional. There are \(h/g=Q/360\)
disjoint pairs in the interval. Thus at least
\[
 \lfloor B/Q\rfloor\,Q/360
\]
sites of that line must be exceptional. For the three comparison
types \(h\mid40\) may be chosen, so \(Q=360\). This proves the
finite obstruction, even with any sublinear number of additional
errors as \(B\to\infty\) for bounded \(h\). A single isolated visit
or an arbitrary nonperiodic connecting path need not be free. Its
affected cells must be accounted for in applying the bound.

## Reproduction and references

Run in this directory with Python 3.10+ and, for the independent
second implementation, C++17. The default Python checks use only
the standard library.

~~~sh
python -B waves.py --replay
python -B passages.py
c++ -std=c++17 -O3 audit_passages.cpp -o audit_passages
./audit_passages waves.dat
~~~

[passages.py](passages.py) derives local lists using representatives
\(0\le x<m\) and uses exact integer vectors of all required differences.
[audit_passages.cpp](audit_passages.cpp) instead chooses representatives
\(0\le x+y<2m\), slides finite windows to count the actual first
visits, and works at common period 360 throughout. It compares every
observed bit with the first in its class. A deterministic projection
onto 192 of the equations filters candidate placements. Each survivor
is checked against all equations, so collisions cannot affect the
conclusion. Both programs print the word parameters and the unique
relative positions. The two-site lower bound in [WAVES.md](WAVES.md)
is a separate result.

The mass query takes the primitive period, the number of copies and
optionally the canonical phase. With no phase it prints the smallest
and largest phase minima. Every integer between them occurs.

~~~text
python -B passages.py 21456 10
19034 19390
~~~

For the 116-step comparison we replay \(k=2\) in
[Hao Ke's six-cell feedback construction](https://github.com/kehao95/langtons-ant-core/blob/b3429c25c33519c14f58f0a7171a857092bbd4cc/defect_synthesis/paper/six-cell.tex).
The two periods beginning at time 14,723 agree with the word \(V\)
in [three.py](../three.py) from its phase 36. For the 2752-step
comparison we replay \(j=0\) in
[imfinn's three-cell detour](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md),
taking the period at 167,037. See [the independent entry check](../../wave/README.md).
The two comparison constructions already provide long nonstandard runs.
The table here compares their complete passage rules and separates
the required histories of this particular catalogue.

For the model that requires every operation to be one of the 23 complete
passages, see [FOREST.md](FOREST.md). The additional restriction on free
changes is essential to its all-depth classification. The 23-rule
classification and the shortest-history results are in the combined
[manuscript](../../paper/cascade.tex).

