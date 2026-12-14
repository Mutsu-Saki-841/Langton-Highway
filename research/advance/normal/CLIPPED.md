# One bounded description for all thresholds and all lengths

This corollary uses [the gap proof](NORMAL.md), its [compact cover](COMPACT.md)
and the prefix estimate. Put trunc(x)=min(x,B+1), also for x=infinity.
For every m and budget B there is a single coordinate reduction that
preserves the following entire vector, on **every** input with at most m
black sites.

    trunc(E), trunc(N_9), trunc(N_10), trunc(N_11), ...

The coordinate reduction itself does not simulate the ant. Two further
conclusions are a linear-size box of representatives for every possible
truncated profile, and a polynomial-time threshold test on binary
coordinates when B is in unary. All results hold without assuming entry.

## 1. The explicit reduction

Use the 9-screen with budget B and cutoff U from [gaps.py](gaps.py).
Set J=ceil((B+1)/104). Compress each diagonal gap independently, keeping
gaps below U+4J and replacing every larger gap g by

    U+4J + ((g-U) mod 4).

This puts all sites within radius m(U+4J+3). If the 9-screen fails, it also
fails on the new seed by the two directions of the screen theorem. All entries
of the vector then equal B+1 because N_9<=N_r<=E for r>=9. Otherwise both
seeds expand from the same U-representative. The new seed retains
min(q_g,J) periods in every expansion parameter. Every match whose added
length changes has at least 104J>=B+1 added letters even on the new seed.
In the formula for N_r the contribution of that match either does not change
or is already at least B+1 on the new seed. The entry formula has the same
property. This proves the claim, including the cases of no matches or no
changed crossing.

The vector is itself short. If there is entry and E>0, start E-1 is bad
at length 21. Thus N_r>=min(E,r-20) for r>=21 by extending to the left.
If E is infinite there are infinitely many bad 21-starts. From B+21
onward the truncated sequence therefore equals trunc(E).

As a result the orders of the initial diagonal levels and their spacing
data, with long spacings distinguished only modulo four, determine
simultaneously all tests N_k<=b and E<=b for k>=9 and 0<=b<=B. The
levels include the ant. This is a finite collection of elementary
integer-linear conditions, even for predicates involving both the positive
and negative answers. It is more specific than merely asserting
semilinearity at one fixed target.

## 2. A linear box for both positive and negative witnesses

The preceding rule provides a canonical representative in a quadratic
box. If uniqueness of the representative is not required, every input
can be replaced by one with the same truncated vector in a box of radius

    28 (m+217m+351020(B+2)+20) + 2(B+1).

The orders, ties and residues modulo four of the spacings can be kept.
This assertion does not impose the original distances or other external
geometric constraints on the witness.

First suppose N_9>B. Stop at the end T of the (B+1)-st bad 9-window.
The number of complete bad 21-starts is at most 217m+351020(B+2). Mark
zero and i+2 for each such bad start i as before. Also mark every
integer time from max(0,T-19) through T. Consecutive pieces are now
standard. For the last long piece before the extra marks use the run
of good 21-starts through T-21. If T-21 is bad the joint at T-19 is
already marked. The cases T<=20 have only single-letter pieces.

Insert both diagonal heights of the marked positions as landmarks in
the respective level orders, with the seed and zero. A spacing of at
least 29 can be shortened by four, choosing c at eleven units from its
inner endpoint in the outward direction. Initial colours are safe even
when neither adjacent landmark belongs to the seed. The finite version of
the contraction proof applies, since the terminal time is marked. The last
19 letters lie in unchanged one-letter pieces. Every complete bad start
through length 21 is preserved in order, with no artificial extra suffix.
The resulting physical prefix is followed by the actual continuation of
the new seed, whatever that may be. Iterate to leave all landmark spacings
at most 28. The retained excess at length nine suffices for the whole
truncated vector. The number of extra terminal marks is at most 20.

Now suppose N_9<=B. Use the simpler landmark construction in Section 1 of
COMPACT.md to get a base of radius at most 28(m+217m+351020(B+1)).
The original is an expansion by some nonnegative vector q. We claim that
at most B+1 individual added gap periods in total are enough to reproduce
the entire truncated vector.

If the original E<=B, retaining all effective periods suffices, since every
effective period adds at least 104 to E. Discard parameters touching no
finite match. Otherwise let r be the first length at least 9 with N_r>B.
It exists and r>9. First restore the exact value at r-1. While there is a
deficit, select a parameter below its original value whose increment
increases the count. Such a choice exists by the sum-of-truncated-lengths
formula. At most N_(r-1) original units of budget are necessary, since
each step increases the count by at least one. Equality at r-1 gives
equality at every smaller length, because each match has already attained
its individual original contribution, and a cap at a smaller length is
no larger. Counts through 21 are invariant independently of this argument.
Next increase the count at r to at least B+1. The initial value there is
at least N_(r-1), so this takes at most B+1-N_(r-1) more steps. Monotonicity
handles every remaining length and E. Each added parameter unit moves any
site by at most two in each ordinary coordinate. This proves the stated
bound.

## 3. Algorithmic scope

Given the list of binary coordinates and B in unary, sort the levels,
normalize, and test the 9-screen. Section 2 of COMPACT.md bounds the number
of simulated steps by a polynomial in m+B+1. Simulate on the bounded
representative. Store the finite set of black cells in a deterministic
dictionary, or just use a list with linear scans. At each prospective
tail, only 104 contacts and the current finite board need to be checked.
There are polynomially many prospective tails. The explicit period test
and a scan of the representative yield the complete truncated vector in
polynomial time. One can also run the smaller 9-screen representative and
lift its counts directly. A binary window length needs only comparison
with B+21 and one lookup. These are input-specific decision and profile
algorithms. They do not assert a polynomial bound in the bit length of a
binary B or a polynomial algorithm for existentially quantified families
with arbitrary extra constraints.

