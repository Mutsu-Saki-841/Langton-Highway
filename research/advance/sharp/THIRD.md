# A further exact interval for the slope and intercept

This is a continuation of [AFFINE.md](AFFINE.md). The hypotheses, the 69,931-state graph, the phase-16 cut and the words $R,G,T_i,P,M$ are unchanged. In particular these are complete one-sided physical trajectories with finite $K=N_{14}$. Arbitrary initial colorings are allowed. Put $X=N_r-28K$ and $d=r-174$. Then
```math
 X\le
 \begin{cases}
 d(K+11)/17 & r=175,176,\\
 (K+7)/5 & r=177,\\
 (14K+36)/41 & r=178.
 \end{cases} \tag{1}
```
Together with the preceding note this determines the smallest intercept in $X\le sK+b$ for every slope $s$ from the displayed slope up to infinity. Write $s_2=d/13$ at $r\le177$ and $s_2=8/23$ at 178. On the **new interval** ending at $s_2$ the answer is $2d-23s$ for $r\le177$ and $20-56s$ for 178. Indeed the witnesses at $K=23$ and 56 give equality at both ends of the respective intervals. Interpolate the two inequalities. For $s_2\le s\le d/10$ the answer is $d-10s$, and for $s\ge d/10$ it is zero.

At 175 and 176 the new line is also tight at $K=40$ by the finite seed generating $T_0T_3R^2T_7R^\infty$. It has mass 181 and counts $N_{175}=1123,N_{176}=1126$. Thus the vertex and the next change of slope in the intercept function are forced there. At 177 and 178 we do not claim a further change precisely at the left endpoints. The strict lower obstruction from the growing constructions in AFFINE.md continues to apply.

## 1. Enumeration of near returns

In chronological order a full return may be followed immediately by the first 180 bits of $R^\infty$ because those bits are the exact word stored at the hub. In particular every return or initial piece $s$ must pass the physical replay of $s(RR)[:180]$. A new candidate in these tests is
```math
 B_i=P M^{3+i} \mathtt{110100001011001111001100001100101101011000011011000}.
```
Use the charge $aX-bK$. In the table let $c=ad-10b$, $e=6b-a(r-176)$ and split at returns of charge $\le-\theta$. The numbers show raw/accepted counts, including the replay test.

| $r$ | $a$ | $b$ | $\theta$ | $c$ | $e$ | full returns above cutoff | positive initial pieces |
|---:|---:|---:|---:|---:|---:|---:|---:|
|175|17|1|21|7|23|33/29|553/553|
|176|17|2|42|14|12|2709/34|546/546|
|177|5|1|13|5|1|2621/24|462/385|
|178|41|14|70|24|2|33/9|152/152|

The accepted full list is exactly $R$ with zero charge, $G$ with charge $-e$ if $e<\theta$, and the $T_i$ with $c-bi>-\theta$. At 176 and 177 also include $B_0,\ldots,B_3$, of charge $a(r-177)-(9+i)b$. The positive initial list consists of $T_i[z:]$, $c-bi>0$, $1\le z\le254-r$, of charge $c-bi$. The finite graph procedure is the potential-and-path enumeration of AFFINE.md with charges doubled for the cutoff routine. It checks the actual words and the pairs (mass in bad 14-starts, charge). This classification is used as a necessary condition, so no converse on individual realizability is needed.

Split also immediately **after** every $B_i$, accounting for that return separately. Discard a nonpositive initial piece if present. In each remaining string put the charge of a turn together with its right leg, the following string of $R,G$ up to the next turn, a split, or infinity. An initial leg has nonpositive charge. For a turn $T_j$ and its right leg containing $g$ copies of $G$ the combined charge is $c-bj-eg$. Call $Y=2j+g$ its score. A turn with a preceding turn and a next turn or infinite leg is called an interior turn. In a string ending at $B_i$, treat the turn just before $B_i$ separately, even if it has a preceding turn.

## 2. A two-sided test with neighboring scores

For any interior turn let $p$ be the score of its predecessor, and write $k$ for the next turn's index, with $k=\infty$ in case of an infinite leg. Then

* $Y\ge6$, and $Y=6$ requires $p=0$.
* If $p\ge6$ and $Y\le10$, then $k\le1$.
* If $p\ge7$ and $Y\le12$, then $k\le2$.
* Before $B_0,\ldots,B_3$ a full turn with a predecessor satisfies $Y\ge6$.

Here $0\le k\le27$ for a finite neighbor, and no left index exceeds 27. To verify these statements grow both legs by the frontier rule in [gate.py](gate.py) and Section 3 of AFFINE.md. Record in addition the number of left $G$'s truncated at 7. A left stop at $T_i[79:]$ supplies $2i$ more for $p$. This suffix is shared by the actual initial turn if it is incomplete. Using the suffix is valid by invariance of the reading under rotation about its end.

A counterexample has $Y$ at most both of the following allowances.
```math
 L(p)=\begin{cases}5&p=0\\6&1\le p\le5\\10&p=6\\12&p\ge7,\end{cases}
 \qquad
 A(k)=\begin{cases}5&B_i\\6&k=0,1\\10&k=2\\12&k\ge3\text{ or } \infty.\end{cases}
```
When the first side stops fix its allowance. If the right side is still growing use that bound on the growing score. At a second stop impose the other allowance as well. There are 5,663 unfinished states with both sides open. After a first stop the numbers with multiplicity at depths 0 through 3 are 34,971, 24,220, 406 and 255. There is no further extension or admissible second stop. If only the right leg is infinite the lower-tip rule eventually chooses the finite left stop. This proves the test.

## 3. A third turn at score twelve

The following suffix cannot occur:
```math
 T_0[79:] R^a T_3 R^b T_6 R^c T_k,\qquad a,b,c\ge0,\quad k\ge3.
```
The alternative with $R^\infty$ after $T_6$ is also impossible. For $k\ge9$ use just $PM^9$ in place of $T_k$.

Here is the finite reduction checked by **check_tower**. Use the pose at the start of the unshortened $T_0$ as the origin and omit its first 79 reads. The four integer anchors are
```math
 0,\ a,\ a-b,\ a-b+c .
```
For each fixed piece use its anchor $t$. For each copy of $R$ use the consecutive integers from the preceding anchor towards the following one, including the former and excluding the latter. In coordinates $(u,y)=(x+y,y)$ the reads of a piece have fixed $u$ values and heights $2t+\delta$ with $-6\le\delta\le8$. This follows from the displacements $(0,-2)$ for $R$ and $(20+4i,2)$ for north-facing $T_i$ and directly checked read ranges. Signs alternate at the turns.

Clip each gap between successive distinct **sorted** anchors at eight, keeping the first chronological anchor at zero by translation. Lengths remain nonnegative. The visits on any fixed horizontal row in the compressed word involve anchor indices in an integer interval of diameter at most seven. Such an interval can be translated back into the original ordered anchors preserving the comparison of each index with every anchor. Indeed across an enlarged gap it meets at most one endpoint, and if it lies strictly inside the gap it still fits. The translated interval is kept intact, so the corresponding row in the original has exactly the same visits, in the same order and with the same colors. Thus compressing cannot introduce a conflict. This argument preserves the order of copies even on decreasing legs.

Now $a,b,c\le24$. For the infinite leg first take $c=b+8$ so the final anchor is eight above the previous maximum. This equality survives compression. Replay of all short words leaves 3,127 consistent prefixes through $R^c$, all with $c<b+8$. The seven possible final tests per prefix all fail. This proves both assertions.

## 4. A return towards the earlier path

At length 178 all turn indices are at most six. Suppose an interior $T_0$ has a preceding **full** turn of score at least six and its own score is $7\le h\le11$. Then it cannot be followed by an infinite leg. If followed by $T_k$, we have $k\le2$ and the leg after $T_k$ cannot contain $6-2k$ copies of $G$. In particular $T_k$ cannot itself be an interior turn.

This is a three-arm test. We give the full reduction because a truncation adequate for two growing tips could lose information on the return trip. The verifier [descent.py](descent.py) uses the two-arm states with the center fixed to $T_0$, at most eleven right copies of $G$, and $T_i$ as the left stop. With $g$ the current left count of $G$ one has $u=20+2h-2g$ between the tips. On a left stop require $g+2i\ge6$. The 4,649 states before a stop yield the following cases.

* When the left side stops first there are 3,400, 1,983 and 128 tests at depths 0, 1 and 2 after that stop. No right stop with the required score or longer path works. This also excludes an infinite right leg.
* When the right side stops first there are 716 successful right attachments with $7\le h\le11$, all with $k\le2$. Keep the word already prescribed. It is a suffix of the path through the new turn. Any contradiction in that suffix and its continuation remains valid independently of the earlier left prefix.

Normalize the left tip to $(0,0)$ as in the two-arm test. Before each transition the frontier stores every visited cell at height at least $l=\min(0,v)-4$ with its first and last colors. Let the new left origin be $(d_x,d_y)$ in the old frame. Store on the transition all **last** colors in the dropped band $[l,d_y+l')$ in the old frame, after applying the new word. Nothing else can later visit that band during the ascent. On the initial node provide a final predecessor that restores the bottom of $T_0$.

After a right stop start the downward scan with the current last colors, tip $(u-20-4k,v-2)$ facing north and $d=6-2k$ copies of $G$ still required. For a downward tip $(U,V)$ it suffices to keep
```math
 U-2d-1\le x+y\le U+9,\qquad y\le V+3.
```
Indeed $R,G$ advance respectively $(0,-2),(-2,-7)$ in these coordinates and read within $[-3,9]\times[-8,3]$ about their start. Until and including the last needed $G$, at most $d-1$ of these horizontal shifts have occurred before any letter block. The retained region only shrinks. Before trying a new word, if $V-8<l$, restore one band by following **every** incoming transition as a separate possibility. Translate the coordinates back, adjoin that edge's stored band and repeat. Above $l$ keep the new colors already obtained, without undoing any visit. Below the initial node there are no unrecorded visits.

Otherwise append $R$ or $G$, require color alternation, update last colors and the tip, and decrement $d$ for $G$. A state consists of the current graph node, the tip, $d$ and this restricted last-color table. Identifying identical states preserves every true finite path, since the next choices depend only on these data. The byte encoding stores two integers per cell, its relative horizontal offset and twice its relative height plus the color, with fixed offsets and no truncation. After 156,678 states there is no transition reducing $d$ to zero. This proves the assertion.

## 5. Charging the strings

First take 175 or 176 and divide charges by $b$. A turn with its right leg contributes at most $7-j-6g$. The first one costs at most seven, and an interior second one at most four. At any later interior position the preceding score is at least six, so a positive contribution needs $g=0$ and $j=4,5,6$. Such a position costs at most three.

* For $j=4,5$ Section 2 forces a next index $k\le1$. For $j=6$ it forces $k\le2$ if the preceding score exceeds six.
* In the remaining case the preceding score is six and its own predecessor has score zero. Thus it is the second turn. If it is $T_3$ with no $G$, Section 3 forces a next index $k\le2$ as well. Otherwise its leg has at least two copies of $G$ and its combined charge is at most $-5$. This already pays the single unit at $j=6$ and leaves the second-turn allowance intact.

Whenever the required next index is at most two and its score is at least six, its leg contains at least two copies of $G$ and pays the positive position in full. These pairs are disjoint. A terminal string therefore costs at most $7+4=11$. Before an arbitrary splitting return the last turn can cost another seven, with an unpaid penultimate turn of at most three, for a total of 21. Before $B_i$ the last turn, if it has a predecessor, has score at least six and costs at most four. The total is at most 15, covered by the normalized cost of $B_i$, at least $35/2$ at 176. There are no such splits at 175.

At 177 a turn contributes $5-j-g$. The first and the second interior allowance are five and two. From position three on, a positive interior contribution requires $(j,g)=(4,0)$ or $(3,1)$ and equals one. There must be a next $k\le1$. If itself interior its score is at least seven, so it pays at least one. Before a general split the bound is $5+2+1+5=13$. Immediately before $B_i$ the last turn with a predecessor has score at least six and costs at most two. If the preceding unit is unpaid then this last turn has $k\le1$ and costs at most zero. Thus the bound before $B_i$ is nine. The terminal allowance is seven.

At 178 a turn contributes $24-2Y-10j$. The first costs at most 24 and a second interior one at most 12. At subsequent interior positions a positive contribution requires $j=0$ and $7\le Y\le11$, and costs at most ten. Its predecessor is full. Section 4 requires a following turn that is not interior. This cannot happen in the terminal string. At a split add at most ten and 24, giving 70, and in the terminal string keep just 36.

These estimates include shorter strings by dropping unused allowances. The splitting returns pay all nontail strings. The four terminal estimates prove (1).

## Reproduction

From this directory, use Python 3.10 or later with assertions enabled. No precomputed graph or solver is required.

~~~sh
python -B third.py
python -B descent.py
~~~

The transcripts are [third-check.txt](third-check.txt) and [descent-check.txt](descent-check.txt). See [baseline](baseline/BASELINE.md) for a complementary classification of individual returns, which is not needed in this proof.

