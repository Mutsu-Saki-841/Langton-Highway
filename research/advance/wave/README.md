# Exact defect counts for imfinn's three-cell family

## Source and scope

The seed family, its 2,752-step wave and unbounded ten-bit defect count are due to [imfinn, *A long detour from three black cells*](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md). That construction gives a sufficient permanent entry time of $229376+6912j$ and counts 1,324 ten-bit defects per complete wave period. We use the same seeds. The independent replay below proves the first permanent entry time and counts **all** defective starts for every window length, including starts at both ends of the wave. The scripts in this directory use no external code or trace data.

Start at the origin facing north, with $x$ east and $y$ north. Read the initial colour at time 0. White (0) turns the ant right and black (1) turns it left. Flip the cell and move one step. For $j\ge 0$ write

$$
v=(-20,-20),\qquad
S_j=\{(-399,-372),(-600,-579),(-200,-217)\}+jv.
$$

Only $S_j$ is initially black. Let $w_j$ be the infinite read word. Our phase 0 of the 104-letter standard period $W$ is

~~~text
10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110
~~~

Write $E_j$ for the earliest time from which $w_j$ agrees with some phase of $W^\infty$. Let $N_r(j)$ count starts $t\ge 0$ at which the length-$r$ word fails to occur in $W^\infty$. Overlapping starts count separately. Time intervals and word slices below are half-open.

## Statement

Put $A=167037$, $U=2752$, $V=w_0[A,A+U)$ and $\mathcal L=\{19788,30128,10160,10149\}$. Let $v_r$ count defective starts in $[0,U)$ of $V^\infty$, using $W^\infty$ for comparison. For all integers $j\ge 0$, $r\ge 1$,

$$
E_j=192508+6912j,\qquad
N_r(j)=N_r(0)+jv_r+
\sum_{\ell\in\mathcal L}\min\{1040j,\max(0,r-1-\ell)\}.
$$

At $E_j$ the ant faces south at $(-156,-212)+jv$, beginning phase 0. The finite tables for $N_r(0)$ and $v_r$ appear in [certificate.txt](certificate.txt), with the rule for reading the histograms given below.

**Shortest unboundedness argument.** Starting at $A+4160j$, the word contains $8+j$ complete copies of $V$ followed by its first 587 letters. The first five letters of $V$ are 01010, absent from all cyclic phases of $W$. Each of those $8+j$ starts is therefore bad for every $r\ge 5$. This is sharp in the window length since $W$ contains all sixteen four-bit words cyclically. The seed varies with $j$ and every member eventually enters the standard highway.

Some exact values are

$$
N_5(j)=2748+63j,\qquad N_9(j)=47630+1096j,\qquad
N_{10}(j)=57150+1324j.
$$

Consequently a single seed works simultaneously for every $r\ge5$ at any requested defect target $n$. The least index in this family giving $N_r(j)\ge n$ for **all** these lengths is $\max(0,\lceil(n-2748)/63\rceil)$, by the nesting of bad starts as $r$ increases. For length 10 alone the least index is $\max(0,\lceil(n-57150)/1324\rceil)$.

For $r\ge 45$ one has $v_r=2752$. Two useful large-window simplifications are

$$
\begin{aligned}
N_r(j)&=112012+5r+2752j &&(104\le r\le 10150),\\
N_r(j)&=E_j &&\Longleftrightarrow r\ge 30129+1040j.
\end{aligned}
$$

## 1. One finite replay and an infinite tail

The function **base** in [wave.py](wave.py) replays the seed $S_0$ for $192508+104$ reads. Set $e=192508$. At time $e$ it checks the stated pose. The next 104 reads are $W$, the heading returns, and the position changes by $d=(2,-2)$.

Let $P$ be the set of sites read during that period, $B$ and $C$ the black sets just before and just after it, and $D=B\mathbin{\triangle}(C-d)$. Directly,

$$
\max_{(x,y)\in D}(x-y)=62,\quad
\min_{(x,y)\in P}(x-y)=56,\quad D\cap(P\cup(P+d))=\varnothing .
$$

Since adding $d$ increases $x-y$ by 4, $D$ misses $R=\bigcup_{n\ge0}(P+nd)$. Every board agreeing with $B$ on $R$ at the same pose produces the same period. Its successor after alignment agrees with $C-d$ on $R$ because $R+d\subseteq R$, hence agrees with $B$ there. Induction proves the entire tail. The preceding bit $w_0[e-1]=1$ differs from $W[103]=0$, ruling out every earlier entry by period 104.

## 2. Extending five intervals without changing the read colours

Use height $h(x,y)=-x-y$, so $h(v)=40$ and $h(d)=0$. The function **geometry** checks five disjoint intervals of the base trajectory. On each $[a,b)$ the read is $p$-periodic, and after its first $p$ steps the heading is restored with displacement $sv$. The three range columns list the minimum and maximum heights of the cells read in the unchanged piece *immediately before* the interval, in its first $p$ steps, and in its last $p$ steps.

| $[a,b)$ | $p$ | $s$ | Before | First | Last |
|---|---:|---:|---:|---:|---:|
| $[9977,29765)$ | 1040 | $+1$ | $[-35,21]$ | $[5,51]$ | $[726,771]$ |
| $[97385,127513)$ | 1040 | $-1$ | $[719,1255]$ | $[1123,1169]$ | $[3,52]$ |
| $[133195,143355)$ | 1040 | $+1$ | $[-33,33]$ | $[19,65]$ | $[368,417]$ |
| $[147257,157406)$ | 1040 | $-1$ | $[393,441]$ | $[359,405]$ | $[7,56]$ |
| $[167037,189640)$ | 2752 | $+1$ | $[-39,67]$ | $[51,107]$ | $[345,398]$ |

The final unchanged piece has minimum height 329. Its infinite tail stays in $[361,371]$ by $h(d)=0$.

Lengthen each of the five periodic intervals by $jp$ letters in its own phase. Keep unchanged pieces of height below 200 fixed, and translate those of height at least 240 by $jv$. These paths join with the right position and heading. A positive crossing starts in place and finishes translated, and a negative crossing starts translated and finishes in place. Lengths need not be multiples of $p$.

The key check is that this prescribed path is physically realizable even when different intervals revisit a common cell. For each site $z$ on the proposed board set

$$
q=\min\{j,\max(0,\lfloor(h(z)-200)/40\rfloor)\},\qquad y=z-qv .
$$

Then $q>0$ implies $h(y)\ge200$, and $q<j$ implies $h(y)<240$. The initial colour of $z$ is that of $y$ on the base board. Indeed every base seed has height at least 417, so a black site on either side forces $q=j$.

We claim that the list of prescribed reads at $z$ equals the ordered list of visits to $y$ in the base replay, including their colours. This holds immediately on the unchanged pieces. On a crossing of length $L=b-a$, extend the base path in both directions by its period with displacement $sv$. A visit to $y$ at local time $0\le t<L$ maps to a visit to $z$ at time

$$
t'=t+qp\quad(s=+1),\qquad t'=t+(j-q)p\quad(s=-1).
$$

This preserves order and colours. Conversely, solving for $t$ from any visit at $0\le t'<L+jp$ gives a visit to $y$ in the periodic extension. The following contradictions, read from the first and last columns of period heights, keep $t$ in the original interval.

| Sign | If $t<0$ | If $t\ge L$ |
|---|---|---|
| $+1$ | $q>0$ yet $h(y)\le\max(\mathrm{first})-40<200$ | $q<j$ yet $h(y)\ge\min(\mathrm{last})+40\ge240$ |
| $-1$ | $q<j$ yet $h(y)\ge\min(\mathrm{first})+40\ge240$ | $q>0$ yet $h(y)\le\max(\mathrm{last})-40<200$ |

Concatenating the lists in time order proves the claim at each site. Since every visit flips the cell, the prescribed colours are exactly the actual reads. This argument requires no global injectivity of the map $z\mapsto y$.

The first four insertions delay the fifth by $4160j$ steps. Its new length is $22603+2752j=(8+j)U+587$. The last unchanged piece, including the bit just before permanent entry, is translated and delayed by $6912j$ steps. This proves the asserted first entry and pose.

## 3. Counting every start, including the joints

For lengths 1 through 19 we count directly in $w_0$ up to but excluding $e$, with sufficient lookahead, and cyclically in $V$. The first four intervals in the table are standard matches and their period 1040 is a multiple of 104. A full inserted period adds no bad starts there. The fifth interval adds $v_r$ per inserted block. In each case insert after the first complete period, well inside an existing periodic segment, so the words crossing its outer boundaries stay unchanged.

For lengths $r\ge20$, all 104 cyclic words of length 20 in $W$ are distinct. Label a good 20-start by its unique phase. Group consecutive good starts into runs with phase advancing by one modulo 104. A run of $a$ starts gives a maximal matching interval of length $\ell=a+19$. It contributes exactly $[\ell-r+1]_+$ good $r$-starts, where $[x]_+=\max(0,x)$. Indeed, every good $r$-word gives a consecutive sequence of such phases, and conversely these overlapping 20-words determine a good $r$-word. The runs partition *starts* even when their matching intervals overlap in letters.

The infinite run begins at $e$ in the base word, since the preceding bit is wrong for the preceding phase. Thus one can count all finite runs from $w_0[0,e+19)$, which includes 19 letters of lookahead. Also none of the 19 words of length 20 straddling a seam $V\,V$ is good. Hence all cyclic runs for $V$ can be counted in $V$ with 19 letters of cyclic lookahead and no run crosses that seam.

Let $H_\ell$ and $M_\ell$ count these runs by matching length in the base and the wave, respectively. The two histograms in [certificate.txt](certificate.txt) give pairs (length, multiplicity), with omitted multiplicities equal to zero. The base has 1,508 finite runs and the wave has 41 runs per period. For $r\ge20$ use

$$
N_r(0)=e-\sum_\ell H_\ell[\ell-r+1]_+,\qquad
v_r=U-\sum_\ell M_\ell[\ell-r+1]_+ .
$$

The checker identifies the first four intervals of the table as four distinct maximal matches. Each length $\ell$ increases by $Q=1040j$ without changing its boundary phases or any other run. Inserting at an interior $V\,V$ seam adds exactly $j$ copies of the wave histogram. In particular, the partial final wave and the two outer seams already counted in the base contribute no extra terms. A lengthened standard match changes the number of bad starts by

$$
Q-[\ell+Q-r+1]_++[\ell-r+1]_+=\min\{Q,[r-1-\ell]_+\}.
$$

This gives the claimed formula, including the short lengths where these corrections vanish. The longest wave match has length 44. In the base there are only five finite matches of length at least 104, the four listed in $\mathcal L$ and one unchanged match of length 10266. Their lengths sum to 80491. These facts give both large-window simplifications and the exact final saturation threshold.

## Reproduction

Use Python 3.9 or later with assertions enabled. From this directory run

~~~console
python -B wave.py
python -B wave.py 1 5 9 10 104 10150 10151 31168 31169
python -B verify.py
~~~

The first command regenerates [certificate.txt](certificate.txt). The second takes $j$ followed by one or more positive window lengths. Its first entry time is 199420, with $N_{31168}=199419$ and $N_{31169}=199420$. The main calculation replays only the base trajectory, regardless of the requested $j$ or $r$.

The extra check [verify.py](verify.py) independently simulates $j=0,1,2,5,13,37$ by complex rotations, compares all pre-entry bits with the proposed insertions, and verifies the infinite tail by grouping visits into rays parallel to $(2,-2)$. If a site in a period has form $u+n d$ for a canonical representative $u$, it visits $u+m d$ at period $m-n$ whenever $m\ge n$. Sorting by $-n$ and then by time within the block checks alternation and the required first colour for each possible suffix of that list. Far enough along each ray the whole list applies and begins with white.

For each pre-entry start this check computes the longest common prefix against all 104 phases by backward recurrence. Its histogram gives the number of defects for every length through saturation, independently of the 20-start argument. The resulting log is [independent.txt](independent.txt). These extra simulations are regression checks. The proof for every $j$ is the five-interval argument above.
