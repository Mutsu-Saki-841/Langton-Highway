# Compact local certificate protocol

All indices start at zero. This document specifies the exact inputs and integer tests for the finite-support result. The additional distance column and offsets serve only the stronger sparsity corollary.

## Words

Start at the origin facing north. A read of 0 turns right and a read of 1 turns left. Flip the cell and advance one unit. On a repeated visit the bit must be the opposite of the previous bit at that cell.

~~~text
W = 10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110
T = 000011011000011000011011
M = 01000010
A = 000111101000010
B = 010000111101000010
C = 1111000010010000111101000010
D = 1100111100110000110010110110101100001101000010
E = 1100111100110000110010110110101100001101100001100001101000010
~~~

* Test nine-letter legality on the cyclic factors of W. In physical marker-free words of length 61 there are 96 possibilities. Each substring [35,56) is a factor of the periodic T. The 24 cyclic length-20 factors of T are distinct. Hence a marker-free infinite tail is eventually T. Its displacement per period is (0,−2), and the first read at (0,−3) occurs at step 23 and is black. Each later period thus needs a new black cell.
* For a marker M ending at or after time 19 the possible 19-letter histories are 0001100001101000010, 1101100001101000010, 0101100001101000010 and 0010000111101000010. Extend each physically one bit at a time, checking only the new length-nine suffix, stopping on the next marker. At depth 61 no live nonreturning branch remains. The returns are A,B,C in the first three histories, and A,B,C,D,E in the last.
* For words of block names, “possible” below means the concatenation prefixed by M passes physical replay. If E occurs and has a predecessor, that predecessor must be A. Indeed DE and EE fail, and BEX and CEX fail for all five X. Similarly XAE requires X=C, XCAE requires X=D or E, and XDCAE fails for all X. Thus each E with at least four predecessors has ECA immediately before it. Infinitely many E force eventual repetition of ECA, a rotation of W starting at index 76.
* In an infinite tail consisting of A,B,C,D form the 49 possible triples XYZ. In each of three rounds retain a triple only if there is a previous retained triple PXY with PXYZ possible and a following retained triple YZQ with XYZQ possible. Test both against the set before that round. The sizes become 37, 36, 33. An actual triple with at least three predecessors in this tail survives all three rounds. The resulting list is precisely [edges.csv](edges.csv).
* The only physical 9-legal, 10-illegal length-10 words are 1100001000 and 0100001001. The first has no 9-legal physical continuation to length 13, the second forces MB at length 26. This supplies enough history for all subsequent markers. After B there can be no first E by the predecessor tests, whereas W repeats E indefinitely. This proves the same-start equivalence as soon as eventual W has been proved.

## Local edge test

For XYZ from the 33 triples put H=MXYZ, expanded as a binary word. Replay H from the origin facing north. Let B0,B1,B2,B3 be the boards after M, MX, MXY, MXYZ. An initial cell read by H takes the colour at its first visit. A cell absent from the visit list has an arbitrary initial bit, shared across every board and every square. The colour at a cut is the opposite of the last read before the cut if present, otherwise its initial colour.

Each 3 by 3 square with lower left corner p=(x,y) has mask

$$ m(B,p)=\sum_{i,j=0}^2 2^{3i+j} [B(x+i,y+j)]. $$

If x+y is even, f(p,m) is entry m of [weights.txt](weights.txt), flattened in reading order from 0 to 511. For odd x+y rotate the mask by (i,j) to (j,2−i) once before looking it up. The table is invariant under a half turn. Both white scores vanish.

Define patch(U,V,W,p) to be f(p,m(V,p)) if the masks of V and W agree at p, and f(p,m(U,p)) otherwise. The summand is

$$ d(p)=\operatorname{patch}(B1,B2,B3,p)-\operatorname{patch}(B0,B1,B2,p). $$

Use all anchors obtained from a visited cell by subtracting offsets (i,j) with 0 ≤ i,j ≤ 2, suppressing duplicates. An anchor with equal B1 and B2 masks contributes identically zero. For each other anchor tabulate d(p) in all assignments on its unknown cells. To eliminate a bit u, collect all terms using u, sum them on the union of their scopes, maximize over u=0,1 pointwise and replace the terms by this one table. Prefer the bit minimizing the size of this union. Once all bits are gone, the sum of scalar terms is the exact maximum C of the total change. Upper bounds C alone would also suffice.

For every row check
$$ h(YZ)-h(XY)\ \ge\ C+1. $$
The heights h come from [states.csv](states.csv). This is the only numerical inequality needed for finite support. The patch sum at a marker uses the previous, present and next boards. At the next marker these become the present, next and following boards. Hence the changes telescope. On a finite black board the sum is finite and nonnegative. Translating to the cut's origin changes the anchor parity by the cut's heading parity (each step changes both). A quarter turn of a 3 by 3 square changes the corner by an even offset, and exchanges the two masks' scoring conventions. This proves invariance for the normalized starting trajectory.

## Optional quantitative addition

Let r(XY) be the offset in the last two columns of states.csv. Use the actual position at the start of Y scaled by 70, plus r(XY) rotated by the current heading. Let (v,e) be Y's displacement and final heading in the north-facing frame. The third column of edges.csv is
$$ D=\|70v+R_e r(YZ)-r(XY)\|_\infty, $$
where R is clockwise rotation. The last column h(YZ)−h(XY)−C−D is at least 1. For an even corner the credits at offsets 3i+j are 480,835,201,1534,1900,1534,201,835,480. Rotate the positions in the same way as the mask for odd corners. Each pattern score is bounded by the total credit of its black sites. The sum per black site over all anchors is 8000.

## Stronger optional density bound

For an initially black set $S$ define its lower radial density as
$$ \rho(S)=\liminf_{R\to\infty}|S\cap[-R,R]^2|/R. $$
An eventually nine-legal trace with $\rho(S)<4000/22817$ is eventually standard. This includes every finite initial set. The strict inequality $4000/22817>1/6$ is convenient for stating a simpler sufficient condition. This is a sufficient bound whose optimality is open here.

The [extra integer table](sparse.txt) gives the context length 9 in tokens, centre index 4, spatial scale 20000, nine credits, then 512 scores. The colour convention and patch rule stay unchanged. The credit test gives 114085 per black cell. Run

~~~sh
python -B advance/compact-nine/sparse.py
python -B advance/compact-nine/sparse.py --direct
~~~

Grow the 33 triples on the right, testing physical replay after prefixing M and requiring each new triple to be in the same list. The counts through length 9 are 33, 96, 270, 686, 1797, 4485, 11295. At fixed length 9 remove words missing either an eight-token overlap predecessor or an eight-token overlap successor. Simultaneous pruning leaves 9919, 8967, 8597 and finally 8542. Each pruning round costs at most one initial token of a genuine infinite path.

For $s=X_0\cdots X_8$ let $B_j$ be the board at the beginning of $X_j$. The local maximum $C(s)$ now compares the two patches on $(B_3,B_4,B_5)$ and $(B_4,B_5,B_6)$. Constrain initial colours by the entire replay $Ms$. Rotating to a northward pose at the start of $X_4$ preserves the score, by the heading and parity observation above. A complete key consists of $X_3,X_4,X_5$ and the known or unknown values in $B_4$ at every site within Chebyshev distance 2 of a site flipped an odd number of times during $X_4$. Every square contributing to the change lies entirely in this set. The other three snapshots restricted to the set are determined by the key. There are 153 keys. Direct elimination over all 8542 edges separately confirms the value of every group. Both routes produce the same SHA-256 for the list of word and maximum pairs sorted lexicographically, one space between fields, decimal numbers without a leading plus and LF line endings.

~~~text
0bf44d289525af817dcc2687db95bd8f2c919cbb0aa52e1b3204bc29c0dd4189
~~~

For $X_4$ let $v,e$ be its local displacement and turn. For $s^-,s^+$ the first and last eight tokens of $s$, construct heights on the 13464 states with orientations $h$ modulo 4 by repeatedly increasing the target height to the indicated bound. Starting from zero gives $0\le H\le485666$. The verifier directly retests all 34168 inequalities
$$ H(s^+,h+e)-H(s^-,h)\ \ge\ C(s)+1+20000(R_hv)_x . $$

On the segment $MX_0\cdots X_{n+7}$ reset all sites outside the visit list to white. This finite reconstruction uses exactly $m_n$ initially black sites, where $m_n$ is the number of sites first read black. Before $B_4$ there are at most $8+4\cdot46=192$ steps. The initial patch sum is therefore at most $114085(m_n+192)$. Apply the inequalities along $n$ successive windows, using each actual heading plus a common offset. Four choices of that offset give the four signed coordinate projections. With $P_i$ the position at $B_i$, telescoping and nonnegativity imply
$$ n+20000\|P_{n+4}-P_4\|_\infty\ \le\ 114085(m_n+192)+485666 . $$
Bounded cut positions would bound $m_n$ for all $n$, a contradiction. For the first exit $\|P_{n+4}\|_\infty>R$ with $R$ large, at most the exiting block and four following blocks can leave radius $R$. Every visited site lies within radius $R+230$. A fixed translation and finitely many earlier flips change the estimate by constants. Divide by $R$ and take the lower limit to obtain $\rho(S)\ge20000/114085$. The marker-free T tail requires $\rho(S)\ge1/2$ independently. This proof only sums potentials of finite reconstructions. The stronger density test is separate from the Lean finite-support result.

