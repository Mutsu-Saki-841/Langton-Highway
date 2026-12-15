# Folded traces and the finite-seed ratio to twelve

Use the notation of [SHORT](SHORT.md). In particular the counts refer
to the entire one-sided trajectory and the initial coloring has finite
support. Then
```math
 \boxed{\quad 5N_{12}\le9N_{11}.\quad}
```
This bound is sharp. A realizing seed has 36 black cells, and starts
with one bad 9-window, three bad 10-windows and five bad 11-windows.
The word and seed check are in [SHORT](SHORT.md). The hypothesis on
support matters. On arbitrary boards a single 12-defect with no
11-defects can occur.

The proof applies to every reading with an eventual standard tail.
For finite black seeds and finite $N_{11}$ this follows from the
[nine-letter theorem](../../compact-nine/README.md), since eventually
all 9-windows are good.

## 1. The excluded language

The blocks $B,C,D$ and $M$ are from
[the five-block description](../../compact-nine/SPEC.md). Here they
serve only as literal words. We require no theorem about parsing
nonstandard readings. Use $T'$ for a rotation of the 24-period.

~~~text
M  = 01000010
B  = 010000111101000010
C  = 1111000010010000111101000010
D  = 1100111100110000110010110110101100001101000010
T' = 110000110110000110000110
~~~

A line of [the fold list](finite11-folds.txt) gives $X,p,q,Z$.
Exclude all words
```math
 X\,L\,D\,R\,Z,\qquad L\in\{B,C\}^*,\qquad R\in\{B,C,T'\}^*,
```
where $L$ has precisely $p$ copies of $B$ and $R$ precisely $q$.
A quota of $-1$ leaves that count unrestricted. Only $X=MD,\ p=-1$
and $q=0,1$ are needed for the displayed bound. We count letters of
a chosen block representation, which suffices even if a literal word
has more than one such representation.

The exclusion of these 19 infinite families uses 583 paired states
in total and at most 45 for any one family. We separately exclude the
[83 literal words](finite11-bad.txt) by the alternating-read test.

## 2. Scanning both arms of a fold

Place the initial site of the middle $D$ at $(0,0)$ facing south.
This block ends at $(3,5)$ facing north. Grow its left arm backwards,
prepending blocks, and its right arm forwards, appending blocks.
For a prepended block choose the unique start heading that gives
the required end heading, then visit its sites in reverse order.
For an appended block compute its ordinary forward visits.

At the two current ends the headings are fixed until an endpoint
word $X$ or $Z$ is used. The continuing blocks preserve the heading.
Their displacements, taken **in the direction of growth** of each
arm, are $(1,3)$ and $(0,4)$ for $B,C$ on either arm, and $(0,2)$ for
$T'$ on the right arm. In particular both arms progress upward.
The endpoint blocks may have other displacements. Each of them is
used only at the final step of that arm.

At a previously read site keep the pair of earliest and latest bits
of the current literal word. Prepending a read requires it to differ
from the earliest bit and replaces that bit. Appending requires it to
differ from the latest bit and replaces that bit. A new site simply
takes its read bit for both entries. These operations are the
alternation test of the main theorem, with the appropriate end of
the list used in each direction.

For each arm compute the least vertical offset of a read over its
possible blocks, **including its endpoint block**. Add this constant
to the height of the arm's present anchor. No future read on that
arm can be lower, since every continuing block raises the anchor.
The algorithm takes the minimum of the two bounds, ignoring any
finished arm. It discards all lower sites and translates this level
to zero and the first active anchor to horizontal coordinate zero.
Nothing discarded can become relevant on a later step.

A state now contains only the normalized anchors, including a finished
flag for each arm, the remaining quotas and the retained pairs of bits.
At each state grow the active arm with the lower bound, breaking ties
to the left. Try all its continuing blocks allowed by the remaining
quota, and also its endpoint if the quota allows stopping. On $B$,
decrease a positive quota by one and leave $-1$ unchanged. Reject
a failed alternation test and mark an arm finished when its endpoint
is used.

This specific order of growing the arms loses no physical candidate.
For any fixed candidate, whichever arm is chosen has its next required
block available, and the alternation check is applied on a contiguous
subword of that candidate. A physical word would therefore reach a
transition completing both arms. The verifier enumerates the reachable
states until closure and checks that no such transition exists.
There is no cutoff on positions or numbers of blocks in this check.

## 3. An upper bound for all physical readings with a standard tail

Scan the future backwards as in Section 5 of the
[main theorem](README.md). For the literal tests remember the longest
prefix of the future belonging to the suffix-closed set of all proper
suffixes of the excluded literal words and all standard words through
length twelve. Any shorter such prefix can be read from this one.
To prepend a bit, attach it to the stored word, reject any excluded
prefix and shorten on the right back to the set. This also records
the two bad-start indicators exactly.

A second component tracks partial matches of the fold families. Try
an endpoint $Z$ starting at each backwards step. Upon completing
it, try any allowed $R$ blocks and switch by reading $D$ as soon as
the quota permits. Then try the allowed $L$ blocks, finishing with
$X$ when permitted. Reading each block is itself performed from
right to left. Keep all alternatives, rejecting completion of $X$.
Roots are the 104 standard phases with both components initialized
by feeding repeated copies of the phase until stabilization. The
closure computation gives 9,048 vertices and 16,378 directed edges.

Assign each transition the weight $5[12\text{ bad}]-9[11\text{ bad}]$
at its destination. The program constructs labels, checks their value
zero at the roots and nonpositivity elsewhere, and checks on each edge
that the label increase covers the weight. The smallest label is $-39$.
Summing along the path corresponding to the actual finite prefix
preceding a standard tail proves the desired inequality.

## Verification

Run `python -B folds.py` in this directory. The
[verifier](folds.py) reads the two text tables and imports
`ratio.py`, `verify.py` and `short.py`. The paired scan is the
function `exclude`. The [reference output](folds.txt) records both
the local and the global computations.
