# Long-window penalties and the exact density of black reads

Definitions of $D$, $W$ and $N_k$ are in [README.md](README.md). The maximum number of black reads over all physical words of length $n$ equals $(3n+h_n)/4$, where
```math
 (h_0,\ldots,h_6)=(0,1,2,3,4,1,2),\qquad
 h_n=(4,5,2,3,4,5,6,3)_{n\bmod8}\quad(n\ge7).
```
Write $L=k-1$ and $R=(52,65,49,39,52,65,78,62)$. For **every** integer $k\ge16$ and every real penalty $a$, the least intercept in $D\le b+aN_k$ is
```math
 b_k(a)=
 \begin{cases}
 +\infty & a<16,\\
 16L+\max\left(R_{L\bmod 8},\ \max_{1\le i\le7}\{13h_{L+i}-(a-16)i\}\right) & a\ge16.
 \end{cases}
```
At the least slope 16 the intercept is $16L+78$. The smallest possible intercept is $16L+R_{L\bmod8}$. The least multiplier achieving that intercept, indexed by $L\bmod8$, is
```math
 (29,93/5,93/4,29,29,29,16,128/7).
```
A sharp witness at every finite point can be taken with no good $k$-window.

## Fixed length

Write $H=4\#1-3n$ so that $D=16n+13H$. Exclude only the three unrealizable factors 11111, 01110, 1011110111101. Keep the longest suffix that is a proper prefix of one of them. There are 20 states, with 33 permitted edges. Start at the empty history and update the vector of maximum $H$ at **exact** length $n$ by taking maxima over incoming edges, adding 1 for 1 and $-3$ for 0. Missing entries are $-\infty$. The vectors at 14 and 22 agree entry by entry, hence so do their subsequent iterates. The maxima at lengths 0 through 22 give the upper bound above.

For an exact witness set
```math
 A=1111011110,\qquad B=11011110,\qquad C=1111.
```
Take the first $n$ letters of $AB^j C$ with the least $j\ge0$ giving enough letters. Starting north, $A$ ends at $(1,-1)$ facing south and reads in $[-1,1]^2$. From a south-facing start each $B$ advances $(2,0)$ with that heading unchanged and reads in $[0,2]^2$ in relative coordinates. The final $C$ reads in $[0,1]^2$. Only neighboring pieces can meet. Replaying $j=0,\ldots,4$ checks all joins and all length-16 windows, including the interior of arbitrarily many copies of $B$. No such window is good. Also $H(B)=0$, so the eight right truncations of $AB^j C$ yield the periodic maxima. The first seven lengths are checked directly.

## Records containing no good window

All $k$-windows are bad, so $N_k=(n-L)_+$. The preceding witnesses attain all fixed-length maxima with this property when $k\ge16$. For $n\le L$ maximize $16(n-L)+13h_n$ to get $R_{L\bmod8}$. Only the last eight lengths matter by periodicity and the smaller values at $n<7$. For $n>L$ each full eight-step extension subtracts $8(a-16)$ from the score. Hence the supremum is infinite below 16. Otherwise it suffices to add the seven displayed candidates.

## Records containing a good window

Let $g_k$ be the number of good starts. Then $N_k=n-L-g_k$, so it suffices to bound
```math
 S_k=D-16N_k-16L=13H+16g_k.
```
In [long.py](long.py), keep proper prefixes of the 44 replay-checked obstructions in [long.txt](long.txt) together with proper prefixes of the cyclic $k$-factors. When appending a letter detect every forbidden suffix before shortening. Add 13 or $-39$ for the letter and another 16 exactly for a good ending. Set a permanent flag on receiving this bonus. From initial score zero at the empty state compute maximum reachable scores and verify every edge inequality. Among states with the flag set this gives
```math
 S_{16}\le68,\qquad S_{17}\le52,\qquad S_{18}\le36.
```
One 68-letter physical record attains all three. For $k\ge18$ use $g_k\le g_{18}$, so $S_k\le36<\min R$. For $k=17$ use $R_0=52$.

For $k=16$ one has $R_7=62$. If $N_{16}\ge7$, the contribution after subtracting $(a-16)N_{16}$ is at most $68-7(a-16)$, dominated by the $i=7$ candidate $78-7(a-16)$. For $N_{16}=0,\ldots,6$ add a counter to the flagged graph, initially $-15$ and incremented for each appended letter that does not give the bonus. Once a good window has occurred, the counter equals $N_{16}$. Stop at the first increment above 6. The respective upper bounds are $-3,10,23,13,26,39,52$, all strictly less than 62.

## Reproduction

~~~text
python -B long.py
python -B long.py 16 128/7
python -B long.py 1000000 16
~~~

The first command regenerates [long-check.txt](long-check.txt). The other two evaluate the formula and return 302 and 16000062. All verifier arithmetic is integral.
