# What can follow a long standard track?

This note addresses a restricted form of the open eight-window question. It gives an obstruction to constructing a counterexample by joining arbitrarily many fixed periodic tracks. The argument applies to patterns of any finite size. The $4\times4$ census is not used.

Use the ant starting north, with read 0 turning right and read 1 turning left, then flipping and moving one square. Let $W$ be its 104-bit repeating word from step 9977 on the white background. A word is $k$-legal when all its length-$k$ factors occur in the cyclic $W$. For a nonempty finite word $C$, write $d_k(C)$ for the number of illegal starts in one period of $C^\infty$. We call a period exceptional here if $d_8(C)=0$ and $d_9(C)>0$.

## 1. A conditional reduction for translated finite patterns

Fix a finite pattern $X$. Suppose a sequence of its translations has **complete** read sequences

$$
  a_0 C_1^{m_1} a_1 C_2^{m_2} \cdots C_k^{m_k} a_k W_*^\infty, \tag{1}
$$

where $k$ and all finite words are fixed, $W_*$ is a rotation of $W$, and all $m_i$ tend to infinity. No common growth rate is assumed. Bounded exponents can be fixed on a subsequence and absorbed into the gaps. The strip decomposition in [STRIPS.md](../STRIPS.md) has this form, although its nonstandard cycles already fail at five bits.

**Theorem.** Suppose $N_8$ is uniformly bounded in (1) and $N_9$ is unbounded. Consider the first power with $d_9(C_i)>0$, and let $C$ be its primitive word. It is an exceptional translating period parallel to the first white-background highway. Rotate by a multiple of $90^\circ$ to give it displacement $(u,u)$ with $u>0$. For the doubly infinite periodic walk write

$$
 s=x+y,\qquad d=x-y,\qquad
 H=\max d-\min d,\qquad D=\max_{i\le j}(s_i-s_j).
$$

Then the following necessary conditions hold.

* The period length exceeds **184**, hence is at least 186.
* It satisfies **$H+D\ge32$** and $(H,D)\ne(22,10)$. This part has **no bound on period length**.
* If $u$ is odd, every visited lane must initially be white in the interior of the track. In particular the two ten-step words in Section 3 cannot use an earlier highway as input, in either direction.

The first two conclusions use finite computations. The last conclusion is a parity argument independent of window legality once the preceding tracks are standard. The assertion concerns the **first** exceptional power. It does not require that later powers also meet these restrictions.

### Why there must be such a power

A fixed power with a forbidden cyclic eight-bit window would contribute arbitrarily many defects, so every power is cyclically eight-legal. The fixed gaps, tail and joins account for only boundedly many nine-bit defects. Thus there is a first power with a forbidden cyclic nine-bit window.

Before this power the number of nine-bit defects is bounded on every prefix. The initial mass $|X|$ is fixed. Apply [the prefix bound in Theorem B](../../local/NINE.md) at length 104. Every earlier power must have all cyclic 104-bit windows legal. A match of 20 bits fixes the phase of $W$ uniquely, so adjacent matches continue at successive phases. Each of these powers therefore repeats a rotation of $W$.

A growing power has zero net turning modulo four and a nonzero translation. Indeed a nontrivial net rotation gives zero displacement after two or four copies. A word returning to the same place and direction would restore all site colors after two such words, by parity of flips. Determinism would then give a bounded periodic trajectory, contrary to the eventual nonzero displacement of the tail in (1). This applies also to the primitive root of each power.

### Why nonparallel drift cannot intervene

Pass to a subsequence with unbounded $N_9$. The initial pattern must affect the trajectory and leave every fixed box. Otherwise the white-background readout or a fixed placement would occur with arbitrarily large $N_9$, contrary to its fixed eventual tail. Up to the first encounter with the translated pattern, the ant follows the white-background walk exactly. Thus that encounter recedes to infinity. The first growing word repeats the standard word by comparison with arbitrarily long initial pieces of this walk. Since the pattern has bounded diameter and is hit on the white-background walk, all its sites lie in a fixed-width band around that diagonal. The finite white-background transient fits in a possibly enlarged band.

Suppose the earliest nonparallel period occurs at or before the first exceptional power. All earlier excursions stay in a fixed-width band by parallelism and the bounded lengths of the gaps. The nonparallel period leaves this band after a bounded number of copies. Its subsequent predicted copies cannot hit any site from the initial pattern or from the earlier excursions. A copy can intersect only finitely many earlier copies of this same word, with a bound independent of the exponents, by its nonzero drift and finite footprint. Hence sufficiently far along this run each incoming color is determined by the same translated earlier visits, or by a previously untouched white site. Once a full copy in this regime is observed, it repeats forever by induction. If the word is standard this contradicts the later exceptional power. If exceptional it contradicts the standard tail. This proves parallelism.

### Passing to a long interior segment

Inside the first exceptional power choose a segment whose length tends to infinity and whose longitudinal distance from every fixed gap, initial site and earlier power endpoint tends to infinity. This is possible by cutting a long interval at the projections of boundedly many bounded sets and retaining the middle of a longest remaining interval. Each preceding standard power either traverses this segment entirely or misses it. Translating the segment along its own line and passing to a subsequence can fix the directions and periodic phases of all active earlier powers. Their transverse offsets have only finitely many possibilities, since all earlier motion stays in a fixed-width band.

For any repeated word of nonzero drift, all interactions among its copies have bounded separation in copy number. Thus in this interior the input and output are exactly those of bi-infinite translating periods. The first exceptional word must be possible on the field left by the preceding standard periods. The rest of this note analyzes that necessary condition. The proof does not assume that every family of translations admits (1), or settle arbitrary eight-legal tails.

## 2. The input and output of a translating word

At a site of **even** $d$ the incoming direction is vertical. At odd $d$ it is horizontal. This follows from alternating axes and the north start. After rotating the axes one must preserve this convention, using a unit translation if needed. In particular the phase of a word and the parity of its starting lane cannot be chosen independently.

For one period of drift $(u,u)$, $u>0$, partition all visits by

$$
    (d,\ y\bmod u).
$$

Within each class sort by **decreasing** $y$ and then increasing step number. These are the visits to a single site in chronological order across translated copies. A representative farther ahead must be shifted by more copies into the past to hit the same site. The bits in each class alternate. The first bit is the required input color, and the opposite of the last bit is the outgoing color. For negative $u$ reverse the ordering of $y$. No colors are constrained at untouched classes.

On a substrate of period two in $y$, when $u$ is even the required input applies at the indicated parity. For odd $u$ it applies at both parities, since consecutive translated copies alternate parity. Several requirements for the same site class must agree.

Encode a lane by $c_{\rm even}+2c_{\rm odd}$, using the parity of $y$. For the standard word the two possible rows of output, in increasing $d$, are

~~~
3 2 2 1 1 1 2 0 1 2 3
3 2 1 0 2 1 1 1 2 2 3
~~~

Each row can also have all 1 and 2 entries interchanged, by shifting the longitudinal phase. Its left endpoint is even. **All 22 classes in the eleven lanes are touched and require white input.** The endpoints are both solid black in the output. [check_wakes.py](check_wakes.py) verifies the four possibilities over every phase and both directions of $W$. It also checks the constants embedded in the native programs against a fresh white-background replay.

It follows inductively that all standard tracks active in the chosen interior are disjoint across lanes. Any two overlapping eleven-lane intervals of equal width would include at least one solid black boundary of the earlier track in the later input. Earlier disjoint tracks cannot have erased this boundary. The admissible field for the first exceptional period is therefore a union of such disjoint rows, white elsewhere. Allowing every row orientation and phase independently only enlarges the class of backgrounds tested.

## 3. Boundary parity and odd displacement

At a minimum lane the incoming step decreases $d$ and the outgoing step increases $d$. On an even lane this is north to east, hence white. On an odd lane this is west to south, hence black. At a maximum the analogous turns are south to west and east to north, with the same colors. Thus every visit on either extreme reads **$d\bmod 2$**. In particular each actual site on an extreme can be visited only once.

If $u$ is odd, each touched lane must have the same input color at both parities. All lanes between the two extremes are touched because $d$ changes by one at each step. Therefore the period cannot traverse any of the half-black lanes in either row in Section 2. Both solid black boundaries have an adjacent half-black lane on the inside. A boundary that is touched must therefore itself be an extreme. These boundaries are even, contradicting the required black input there. Only white lanes can be used.

Two attractive short candidates illustrate the obstruction. Both are cyclically eight-legal. With the indicated starting axes their lane inputs and outputs are

| Word | Heading | Drift | Lanes | Input | Output | Missing cyclic nine-bit factor |
|---|---|---|---|---|---|---|
| 0000111101 | north | $(1,1)$ | $-1,0,1,2$ | 1000 | 0001 | 101000011 |
| 0000101111 | east | $(1,1)$ | $-1,0,1,2$ | 1110 | 0111 | 110000101 |

The north start is at $(0,0)$ and the east start at $(1,0)$. Neither input is white. Changing the phase, reversing the diagonal by a half-turn, or adding more disjoint standard tracks does not remove the obstruction. The argument relies on the period-two **incoming field**, not on a claim about arbitrary initial colorings.


### A consequence for a possible counterexample

A consistent translating period with white input can itself be realized as a permanent trajectory from some finite initial black set. Place time zero at a copy boundary. The union of the negative copies and the union of the nonnegative copies intersect in only finitely many sites, since the drift is nonzero. On this intersection put black precisely where the negative copies would have made an odd number of flips. Put white elsewhere. Every future first read and revisit now agrees with the periodic word, by the ordering of Section 2. A rotation and translation restore the required start. Thus an exceptional first period of **odd** drift in (1) would also produce a finite initial configuration that never enters the standard tail.

### A separate bound from the flow between adjacent lanes

Write $a_d$ for the number of crossings from $d$ to $d+1$ per period. The reverse count is equal, because the transverse walk is closed. Write $n_d=a_{d-1}+a_d$ for the visits to lane $d$, and $T_d$ for the number of black output sites minus black input sites in its quotient classes. Then $|T_d|\le u$ and $\#0-\#1=T_d$ on that lane.

On an even lane a black turn continues through the lane, while a white turn returns to the side of entry. On an odd lane white and black exchange roles. The through turns in both directions are equally numerous, say $p_d$ each. Thus

$$
 n_d=4p_d+(-1)^dT_d,\qquad p_d\le\min(a_{d-1},a_d).
$$

In particular $a_d\le 3a_{d-1}+u$ and the same inequality holds after interchanging the two crossing counts. Starting at the zero exterior counts on both sides, a period of length $L$ satisfies

$$
 L=2\sum_d a_d \le u\sum_{j=0}^{H-1}
      \bigl(3^{\min(j+1,H-j)}-1\bigr).
$$

On white input the two extreme lanes are even and $H$ is even. Since $T_d\ge0$, the odd-lane recurrence improves to $a_d\le3a_{d-1}$, again in either direction. The successive bounds from each edge in units of $u$ are $1,3,10,30,91,\ldots$. Thus for $u=1$, even $H=8$ allows at most $4(1+3+10+30)=176$ steps. The length exclusion below forces $H\ge10$ for unit drift. It also forces $H\ge8$ for $u=3$, since $4(1+3+10)\cdot3=168$.

## 4. A common starting record for the finite checks

Consider the entire two-sided walk with positive drift. A record is the first visit to a given height $s$, so all earlier heights are strictly smaller. Each height has such a visit. At an even record the incoming direction is north, and the two preceding steps increase $s$, first east then north. In particular the most recent bit is 1. The collection of even record locations repeats up to translation in the longitudinal direction. Choose an even record with the least $d$ among them and shift it to the origin. This preserves the lane parity. Every later even record has $d\ge0$. Ties are allowed and can give different markings of the same period. The next copy of the marked record is at $(s,d)=(2u,0)$.

In the half-plane $s\ge0$, first visits see the input field because no prior visit occurred there. In $s<0$ permit either color on a new site unless a known prehistory fixes it. Every repeat at a site must alternate the bit. At each step the new eight-letter window must be legal. We can reject any partial path for which the colors required in $s\ge0$ cannot be realized on a union of the rows of Section 2.

To check the latter condition, start ten lanes before the leftmost possible observed lane. Advance either one white lane or one eleven-lane row starting at an even index, testing all four phases and orientations against the required colors. Reaching beyond the rightmost observed lane is sufficient. Rows wholly outside the tested range are immaterial. [sweep.cpp](sweep.cpp) caches this decision on the exact four masks of required white and black colors at both parities. The hash is used only for lookup with full equality.

### Thirty-two steps of prehistory

Run the turn rule backwards for $K=32$ steps ending at the record, allowing all past colors compatible with a real trajectory. The previous position is fixed by the current heading. At a repeated position in this backwards enumeration the newly prepended bit must be the opposite of the latest known earlier-in-reverse bit. Keep only histories with $s<0$ before the mark, legal internal windows and the given span and lag limits. For $H,D\ge12$ there are 434 histories in the reported runs.

Record for each option its bits, its starting pose, its minimum and maximum lane, and the known colors just before the marked step. During the forward search keep a subset of these options. Discard an option when it contradicts a negative-site first read, the joint span bound, or a window straddling the mark. Future sites at $s<-D$ need never be queried. These tests only discard incompatible histories. Skipping the prehistory and permitting all negative-site first colors is also valid, at higher cost.

## 5. The period bound

The length test in [sweep.cpp](sweep.cpp) searches an entire period consisting of a forward prefix of $n$ steps and a translated copy of one of the $K$-step histories. At most $M$ steps are allowed for the prefix. For a proposed period shorter than $K$, repeat the word until its length is between $K$ and $2K-1$. This preserves physical consistency, positive drift, cyclic eight-legality and a positive number of defective cyclic nine-letter starts.

**Geometry is automatic here.** Use vertices consisting of the last eight legal bits and a heading. Append a bit only when the new eight-letter window is legal and the nine-letter window is consistent with repeated visits. There are 88 such nine-letter words. Starting with value zero at every vertex, maximize the sum of height changes under each transition. Let $A(k)$ be the largest gain over all lengths at most $k$. Arbitrary initial heading and rotational symmetry give the same upper bound for either sign of either coordinate $s,d$. The independent Python computation gives

| $k$ | 52 | 64 | 80 | 92 |
|---|---:|---:|---:|---:|
| $A(k)$ | 20 | 22 | 28 | 30 |

The shorter cyclic arc between the two extreme lanes bounds $H$ by $A(\lfloor L/2\rfloor)$. A largest fall in $s$ can be taken within one period because of positive drift. If the falling arc is longer than half a period, the complementary arc gains the fall plus $2u$. Thus the same bound holds for $D$. The run with $M=152$ and $H=D=30$ therefore covers every length through $184$.

**Closing a prefix.** At the prefix endpoint let $(s,d)$ be its coordinates. A retained history starting at $(s_b,d_b)$ may close it if $d=d_b$, the headings agree, and $s-s_b=2u$ is positive and exceeds every preceding height. Join the prefix bits and the history bits. Verify all cyclic eight-letter windows, count cyclic illegal nine-bit starts, and sort visits by the quotient rule of Section 2. Reject inconsistent revisits and impose the actual input constraints on the field. The hypothesis requires at least one bad nine-letter start.

Three finite shortcuts in the code are upper bounds for this same search.

1. With at most $M+K-n$ steps remaining, the gain table $A$ must suffice to return the transverse coordinate to zero and to clear every earlier height.
2. For each suffix starting pose and seven-bit history, require the next seven windows at their join to be legal. Assign value $-s_b$ to the pose, taking a maximum over histories. Extend this table backwards for up to $M-n$ additional turns by maximizing height gain on legal edges, also permitting a shorter continuation. If even this upper bound cannot clear every earlier height, no candidate is lost by stopping.
3. For the final 24 prefix steps a finer version retains sets of suffix identities. With required additional gain $g\ge1$, accept an immediate suffix if it clears the threshold. Otherwise prepend a legal step of height change $z$ to a shorter continuation with required gain $\max(1,g-z)$. Retaining the shorter solutions covers every length up to the limit. A gain exceeding $A(24+K)$ cannot occur on any real continuation. This recurrence considers only the letter and pose conditions, so intersecting with the retained histories is safe.

For each run the following counts are marked joins, not distinct necklaces.

| Period limit | Forward nodes | Pose joins | Cyclic eight-legal joins with a nine-bit defect | Compatible results |
|---|---:|---:|---:|---:|
| 128 | 664,185 | 40,695 | 6,608 | 0 |
| 160 | 46,618,874 | 1,436,864 | 215,359 | 0 |
| 184 | 1,300,763,054 | 59,988,265 | 12,956,277 | 0 |

A control run allows any period-two field and includes the legal nine-bit case. Through 104 steps it finds two marked standard rotations and seven powers of each ten-step word. The tested powers have lengths $40,50,\ldots,100$ because the complete history requires 32 steps.

### Independent shorter enumeration

[periods.cpp](periods.cpp) uses no field constraint or prehistory during its walk. It directly generates possible marked periods of length 10 through 128, discards proper powers and compares each site's first and last colors with the next occupied translate in its lane. The short Python test also excludes periods shorter than ten. The native run found 1,601,689 marked primitive words after the cyclic tests, of which 1,381 have consistent translates on some input. Only two are possible on an arbitrary longitudinal period-two field, namely the two ten-step examples up to rotation. Neither is compatible with a union of standard tracks. See [periods-128.txt](periods-128.txt).


## 6. Arbitrary lengths under geometric bounds

The other mode of [sweep.cpp](sweep.cpp) never guesses a terminal time or a translation vector. It grows the walk from the marked record, maintaining the maximum height seen and the smallest and largest visited lanes. Reject a path outside the given transverse span or fall bounds. At a new even record of height $s\ge D$, after at least nine steps, save

* the current lane and $s\bmod4$,
* the previous eight read bits,
* the flip parity at every site in layers $s-D,\ldots,s-1$, relative to the incoming field.

The heading is always north and all sites at height at least $s$ are untouched. The possible incoming fields all have longitudinal period two in $y$. Thus equality of two saved records gives the same actual colors on their saved layers, after translation, for **each** field that remains compatible with the path so far. Indeed the height difference is divisible by four and $d$ is unchanged, so $y$ shifts by an even number. It is immaterial that the sets of fields consistent with the two prefixes may differ. Complete the later prefix by any one field, and compare the records in this same field.

The segment between the two records never goes below the earlier saved layers. It therefore repeats indefinitely by determinism. Compare the cumulative count of bad nine-bit windows ending before the two record times. The difference counts one full period, including crossing windows because the previous eight bits agree. A zero difference means no more nine-bit defects on the periodic continuation. Even if the initial finite path contained a defect, it cannot then be the beginning of a two-sided exceptional period.

Each test below stops at an explicit step guard. Hitting the guard without a repeat or a disqualifying violation would leave an unresolved path and invalidate that run. There were no such hits.

| $H$ | $D$ | Visited nodes | Repeating paths | Longest search | Repeats with defects |
|---:|---:|---:|---:|---:|---:|
| 10 | 9 | 25,646 | 2 | 406 | 0 |
| 14 | 12 | 46,207,494 | 4 | 428 | 0 |
| 18 | 10 | 48,031,895 | 4 | 418 | 0 |
| 16 | 13 | 318,375,646 | 373 | 706 | 0 |
| 12 | 16 | 325,411,741 | 4 | 532 | 0 |
| 22 | 10 | 536,630,144 | 48 | 616 | 0 |
| 10 | 20 | 181,778,670 | 4 | 636 | 0 |

An independent implementation, [frontier.cpp](frontier.cpp), enumerates each possible lane interval and every concrete projected incoming field first. It uses no backward history except the single known preceding bit, and saves actual colors instead of flip parities. With $(H,D)=(14,12)$, it checked 4,743 interval-field pairs, 20,572,389,532 visited nodes and 22,377 repeats, all without defects. The longest path reached 648 steps and there were no unresolved paths. See [frontier-14-12.txt](frontier-14-12.txt). Different markings and alternative negative-site colors make the two repeat counts different.


### One bound on the sum

The same computation can impose $H+D\le F$ without trying every rectangle separately. If the span seen in the current prefix is $h$, any continuation meeting this bound has fall at most $F-h$. Reject if the largest fall so far already exceeds $F-h$. At a record save the last $F-h$ layers, waiting until their lowest height is nonnegative. This number can only decrease as the path grows. When comparing with an earlier record, that record has stored at least as many layers. The entire intervening path stays within the current fall allowance, since the largest fall so far was checked against this allowance. The deterministic repetition argument therefore applies with the shorter of the two stored histories.

| $F$ | Nodes | Repeats | Longest path | Unresolved | Repeats with defects |
|---:|---:|---:|---:|---:|---:|
| 26 | 177,786,170 | 4 | 532 | 0 | 0 |
| 29 | 1,843,049,217 | 418 | 706 | 0 | 0 |
| 31 | 18,209,168,166 | 24,847 | 756 | 0 | 0 |

## 7. Reproduction and scope

Run the following from this directory with Python 3.10 or newer and a 64-bit C++17 compiler. The programs are single-threaded and require no solver or external data files. The Python checker uses the neighboring white-background replay in [check_strips.py](../check_strips.py). The timings of different compilers and machines will vary. For the longest runs use an optimized build.

~~~sh
python -B check_wakes.py
c++ -O3 -std=c++17 sweep.cpp -o sweep
./sweep 30 30 72 controls
./sweep 30 30 96 finite
./sweep 30 30 128 finite
./sweep 30 30 152 finite
./sweep 10 9 1024
./sweep 14 12 1024
./sweep 18 10 1024
./sweep 16 13 1024
./sweep 12 16 1024
./sweep 22 10 1024
./sweep 10 20 1024
./sweep 26 26 2048 sum
./sweep 29 29 2048 sum
./sweep 31 31 2048 sum
~~~

For the two independent checks run

~~~sh
c++ -O3 -std=c++17 periods.cpp -o periods
./periods 128
c++ -O3 -std=c++17 frontier.cpp -o frontier
./frontier 14 12 1024
~~~

The reference outputs are [sweep-check.txt](sweep-check.txt), [periods-128.txt](periods-128.txt) and [frontier-14-12.txt](frontier-14-12.txt). Each successful exclusion run prints zero compatible exceptional results. The arbitrary-field control intentionally returns positive cases. The main finite test uses the third argument as the **prefix** limit, adding 32 steps for a complete period. In the other two modes the third argument is a guard whose unresolved count must be zero.

These computations exclude the indicated periodic mechanisms. They leave longer periods outside the geometric bounds, families with no bounded number of power blocks, and the unrestricted eight-window question open.

