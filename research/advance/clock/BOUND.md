# A square escape bound with base (3+√17)/4

Let the ant start inside a square of $n$ by $n$ lattice cells. The initial coloring, including its values outside the square, and the heading are arbitrary. Write $T$ for the first exit time, counting the exit move. The clock below proves
```math
 \boxed{T\le18q^n,\qquad q=(3+\sqrt{17})/4=1.7807764064\ldots .}
```
No eventual periodicity, sparsity, or factor-legality hypothesis is used. This improves the asymptotic base 3 in [Hao Ke, An ant on the clock, v0.4.1, Theorem 1.1](https://www.kehao.me/papers/langtons-ant-clock/paper-v0.4.1.pdf). We adopt the idea of a weighted signed coloring and a heading correction. For context see also [Kossi Roland Etse, How Long Can the Escaping Ant Be Confined?](https://arxiv.org/abs/2606.26677). Section 5 proves a barrier in the class of clocks with a single diagonal weight sequence. A lower bound for this proof method is not a lower bound for the actual escape time.

[verify.py](verify.py) is a stand-alone exact checker. It takes [blocked.txt](blocked.txt) as its only input. Use Python 3.10+ with assertions enabled and run `python -B verify.py`. There is no floating point arithmetic or optimization package in the proof. A separate [hand proof](../compact-eight/CLOCK-SHARP.md) obtains the same exponential base with a larger coefficient.

## 1. Direction words

Write $s=x+y-c$, $c$ a fixed integer, $\chi(z)=(-1)^{x+y}$. Put $\sigma=\chi(P)$ for a vertical heading at $P$ and $\sigma=-\chi(P)$ for a horizontal heading. Each step changes both parities, so $\sigma$ stays fixed. Define $a,b=\pm1$ to be the incoming and outgoing changes in $s$ at one update. The initial $a$ is given by the heading. If $\delta=1$ when reading white and $-1$ when reading black, direct inspection of the turns gives
```math
 ab=\delta\sigma\chi(P).
```
Use 1 for a positive direction and 0 for a negative direction in the input file. These bits indicate changes of $s$, not colors. The successive axes alternate. A direction string determines the sequence of position coincidences independently of its first axis. At consecutive visits to a cell the products $ab$ must alternate, which is also sufficient by assigning first-visit colors. For each of 29 strings of lengths 6, 10, 14 or 18 in the input file the checker finds a same-product collision. Thus every physical sign string avoids them. Negating all signs also preserves the collision test.

Retain the longest suffix of the sign string that is a nonempty proper prefix of a forbidden string, always allowing either one-bit suffix. Initialize with the incoming sign. Every shorter candidate is a suffix of the retained one. Append $b$, rejecting if any forbidden suffix ends, and shorten again. This 154-state automaton with 228 edges keeps all physical paths. Each edge $i\to j$ carries $b$ and $g=ab$.

## 2. The homogeneous part

Construct labels $h_i\in\mathbb Q(q)$ in $[-5/2,7/2]$ with
```math
 z=q^b h_j-g-h_i\ge0. \tag{1}
```
Initialize a state with a negative self-loop of product $1$ to $-q/(q-1)=-q-1/2$ and all others to $+\infty$. Take minima with the right sides of $h_i\le q^b h_j-g$. Thirteen passes, counting the final stability check, suffice. Recheck (1) independently on all edges. There are 156 tight edges. The arithmetic uses $2q^2=3q+1$ and $q^{-1}=2q-3$.

Run two copies simultaneously, on the signs and on their negatives, from either pair of opposite one-bit starts. This gives 212 reachable pairs and 306 edges. Write a pair as $v=(i,i')$. The slack on the second copy is $y=q^{-b}h_{j'}-g-h_{i'}$. The leading correction at a position of height $s$ is $q^s h_i+q^{-s}h_{i'}$. For the field with weight $q^s+q^{-s}$ the combined change including this correction is $q^s z+q^{-s}y\ge0$.

## 3. Strict progress at the critical base

Let $r(s)=\min(7,\max(-7,s))$. For $j=0,\ldots,7$ let $B_j$ be the successive integers
```math
 1000,\ 837,\ 407,\ -93,\ -265,\ -35,\ 265,\ 175.
```
Put
```math
 f(s)=q^s+q^{-s}-B_{|r(s)|}/500,\qquad
 J(s,v)=q^s h_i+q^{-s}h_{i'}+A(r(s),v)/3000.
```
Here $A$ is a table of integers between $-25455$ and 0 defined by the difference inequalities below. Use the clock
```math
 \Phi=-\sigma\sum_{z\in B\cap Q}\chi(z) f(s(z))+J(s(P),v)
```
where $B$ is the current black set and $Q$ the square. Between internal states the only cell that changes lies in $Q$. Thus the increase at an edge $v\to w$ is
```math
 q^s z+q^{-s}y+\frac{g B_{|r(s)|}}{500}
      +\frac{A(r(s+b),w)-A(r(s),v)}{3000}.
```

Make a finite graph with vertices $(r,v)$, $-7\le r\le7$. For $|r+b|\le7$, use an edge to $(r+b,w)$ with $L=q^r z+q^{-r}y$. Additionally at $r=\pm7$ include the edge to $(r,w)$ for the same underlying transition. Set $e=7+\mathbf1_{rb<0}$ and take $L=q^e z$ at the positive end, $L=q^e y$ at the negative one. This is a lower bound for the homogeneous increment whenever both clipped levels stay at that end, since a move towards the center in this case starts at absolute height at least eight.

Write $u,u'$ for the endpoints of any such finite edge. Require
```math
 A(u)\le A(u')+\lfloor3000L\rfloor+6gB_{|r|}-1000. \tag{2}
```
Starting at zero and lowering labels to meet the right sides gives the stated range in 18 passes. Rechecking (2) takes 4,896 comparisons on 3,180 vertices. Exact floors of $(i+jq)/d$ use the integer square root of $17j^2$, rounding the radical down for positive $j$, and using $-\lfloor\sqrt{17j^2}\rfloor-1$ for negative $j$. Equations (1) and (2) prove an increase of **at least $1/3$ per update**. In particular an infinite internal path is impossible.

## 4. The coefficient 18

Assume the square has coordinates $0\le x,y<n$ and take $c=n-1$. For $k\ge1$ let $D(k)$ bound the escape time from $x,y\ge0,\ x+y<k$, and $D(0)=0$. Branch on either color at the first visit to a site and use the forced color at all later visits. From all positions and four headings the exact maxima $D(1),\ldots,D(6)$ are
```math
 1,\quad 3,\quad 7,\quad 17,\quad 27,\quad 45 .
```
The numbers of internal search nodes are $4,24,144,916,6286,52654$. No length cutoff is used. This also covers the opposite corner by a half-turn.

The range of the field is at most
```math
 S_n=\sum_{|s|<n}(n-|s|)f(s)
 \le\frac{2q}{(q-1)^2}(q^n+q^{-n}-2).
```
Indeed $f(s)\ge0$, and the positive contribution $1000n$ in the subtracted sum dominates the three negative entries even when counted twice. The remaining geometric sum has the displayed value.

For $0\le M<n$, $k=n-1-M\le6$, start the clock at the first internal state with $|s|\le M$ and stop it at the last such state. Their correction difference is at most $6(q^M+q^{-M})+9$. There are at most $D(k)$ earlier and $D(k)$ later internal positions, each group in a single corner triangle. If there is no such state, the whole path stays in a single corner until exit. Counting internal positions, including the last one, gives
```math
 T\le 1+2D(k)+3S_n+18(q^M+q^{-M})+27. \tag{3}
```

For $n\ge15$ choose $M=n-7$. We have $6q/(q-1)^2<17.53$, $18q^{-7}<0.32$, and $136<0.15q^{15}$. Thus (3) is at most $18q^n$. For $3\le n\le14$ the checker tries every permitted $M$ and takes the best integer bound. In order it gives
```math
 94,\ 156,\ 284,\ 532,\ 969,\ 1745,\ 3142,\ 5622,\ 10061,\ 17987,\ 32123,\ 57320.
```
The first two squares have exact maxima 1 and 6 by direct simulation. This proves the theorem. By allowing $k$ to increase to infinity slowly in (3) and using the proved square bound for $D(k)$, the upper limit of $T/q^n$ is at most $6q/(q-1)^2<17.53$.

## 5. A matching obstruction for single-diagonal additive clocks

Consider any fixed weight function $f:\mathbb Z\to\mathbb R$ and any correction $J$ bounded in absolute value at each fixed level $s$, uniformly over the other position coordinate, heading, physical history and board. Take
```math
 -\sigma\sum_{z\in B}\chi(z) f(s(z))+J
```
on finite-support boards. Suppose its increment is always at least one on physical paths, allowing history initialized at the beginning of each path. The preceding clock multiplied by three is in this class. We prove $f(n),f(-n)\ge c q^n$ for all large $n$ and some $c>0$.

A path alternating positive and negative steps can have arbitrary finite length without a repeated cell. It uses just levels $k,k+1$. Take its initial incoming sign opposite its first step. Every product is $-1$. Sum the clock inequalities, divide by the number of pairs of steps and let this number tend to infinity. It follows that $f(k)+f(k+1)\ge2$ for every $k$, with no sign restriction assumed on $f$.

Now start at level zero with incoming sign $+$ and take
```math
 +^n\, -\, +\, -^n
```
as outgoing signs. The two peaks are at level $n$ and the valley is at $n-1$. These paths have no repeated site. For example with the first peak at the origin and vertical arrival, the rising arm has $x-y\in\{0,1\}$, the intermediate point has $x-y=-1$, and the falling arm has $x-y\in\{-2,-3\}$. Each arm is monotone in height. Any such finite path is realized by its first reads. With $C$ bounding the correction at level zero and $F_n=\sum_{k=0}^n f(k)$, telescoping gives
```math
 2F_n-3F_{n-1}-F_{n-2}+f(0)
 =2f(n)+f(n-1)-2F_{n-1}+f(0)
 \ \ge\ 2n+2-2C,\qquad n\ge2.
```
The alternating paths give $F_n\ge n- |f(0)|$, by pairing adjacent indices. Once the last right side minus $f(0)$ is positive, induction in the recurrence gives $F_n\ge c_1q^n$ for some $c_1>0$. Also $2f(n)\ge F_{n-1}+F_{n-2}+2n+2-2C-f(0)$, giving the claim. Negate the signs for negative levels.

In particular any such fixed clock has range at least of order $q^n$ on centered squares, even with the ant at the central level, by toggling one corner at the initial time. This is a restriction on uniform clocks of the displayed form. It leaves open faster arguments using a different field, simultaneous spatial information, or a different family for each square size.

