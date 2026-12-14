# A parity change in a joint maximum

Let $J_r(B,R)$ maximize $N_r$ over translated square masks with $N_5\le B$ and anchor radius at most $R$. The example below uses [the joint menu](../joint/data/menu.csv.gz), [the growing-cost rows](../joint/data/positive.csv) and their coverage theorem. Run [slice200.py](slice200.py) to reproduce the arithmetic without the joint solver.

## An alternating optimum

For every integer $R\ge56$, put $r=52R-960$. Then

$$
 J_r(200,R)=
 \begin{cases}
 52R+9493 & R\text{ odd},\\
 52R+9522 & R\text{ even}.
 \end{cases}
$$

Witnesses are 0x0172 at $(-R,26-R)$ for odd $R$ and 0x54DA at $(-R,22-R)$ for even $R$. The optimum increases by 81 and 23 in alternation although the length increases by 52 each step. The endpoint is sharp. At $R=55$ the actual value 12414 exceeds 12353. These are maximizing examples. A menu retaining one witness per comparison does not determine the full set of ties.

The two underlying ordinary rows also illustrate the need to check both parities when pruning. The 0x54DA row starts at radius 142 and the 0x0172 row at radius 143. Both have cost 200. The static part of the former exceeds the latter by at least 39 on the entire range $r\ge20$. Their moving thresholds at the respective bases are 6391 and 6476. At even $R\ge144$ the former row gets one more 104-step extension, so it wins at every length in this range. At $R=143$ and $r=6476$ the values are 16906 and 16929. The second row wins. At $R=144$ with the same length they are 16991 and 16929.

## Five terms per parity

For $R\ge25$, $r\ge100$ and $\epsilon=R\bmod 2$ one has

$$
 J_r(200,R)=\max\left(12414,\ 
       \max_{(a,h)\in P_\epsilon}\min(r+a,52R+h)\right).
$$

| Even $R$, pair $(a,h)$ | Mask and base | Odd $R$, pair $(a,h)$ | Mask and base |
|---|---|---|---|
| $(10549,9433)$ | 0xE512 $(-145,-119)$ | $(10549,9485)$ | 0xE512 $(-145,-119)$ |
| $(10515,9522)$ | 0x54DA $(-142,-120)$ | $(10453,9493)$ | 0x0172 $(-143,-117)$ |
| $(10432,9559)$ | 0x51C4 $(-140,-122)$ | $(10447,9522)$ | 0x02B5 $(-141,-121)$ |
| $(10427,9564)$ | 0x595D $(-139,-123)$ | $(10427,9616)$ | 0x595D $(-139,-123)$ |
| $(10414,9672)$ | 0xCDE8 $(-139,-123)$ | $(10414,9724)$ | 0xCDE8 $(-139,-123)$ |

Both lower endpoints are sharp for this formula. $J_{100}(200,24)=12392$ and $J_{99}(200,25)=12413$. For the shorter lengths $1\le r<100$ the value at $R\ge25$ equals the value at 25. At fixed $R$ only finitely many placements are admissible, so the onset maximum follows by sending $r$ to infinity. For $R\ge25$ it is

$$
 \max(12414,\ 9672+104\lceil R/2\rceil).
$$

### Verification

The 27 growing-cost roots all begin at cost at least 285. The admissible C rows have either zero moving terms (1336 rows) or one (25 rows). Keep the notation of [the coverage proof](README.md).

For a row with one moving term, put $u=\rho+((\epsilon-\rho)\bmod2)$, with residue 0 or 1. For this parity, $104\lfloor(R-\rho)/2\rfloor=52(R-u)$. Dropping all fixed penalties bounds the score by $\min(r+a,52R+h)$ with $h=a+e_1-52u$. Discard any pair bounded in both coordinates by another pair. The five pairs in the appropriate column remain.

For a static row with onset $A>12414$ keep just one copy of its longest fixed match $L$. Its score is at most $\min(r+A-L-1,A)$. Feasibility implies $R\ge u$, so the pair $(A-L-1,A-52u)$ gives an upper bound of the same form. Every such pair lies below one of the five pairs in both coordinates. Static rows with smaller or equal onset are covered by the constant. The shorter-window check separately compares the unconstrained upper bounds for each $r<100$ with the feasible scores at radius 25.

For the lower bound, 0xF055 at $(25,-10)$ attains 12414 from $r=100$. A term improving 12414 must satisfy $r\ge12415-a\ge1866$. For each displayed base with radius $\rho$ take $n=\lfloor(R-\rho)/2\rfloor$ and subtract $(2n,2n)$ from its anchor. At $n\ge0$ all fixed penalties vanish at the required lengths. At $n<0$ we look up this earlier placement separately. For each parity exactly 214 such radius and row pairs require a check after imposing $52R+h>12414$. In every case the placement has cost 200, onset $52R+h$ and one longest match with length plus one equal to $52R+h-a$. Its other matches have length below $12415-a$. This proves attainment using only actual earlier placements. No extension of an ordinary ray to negative indices is assumed.

Each displayed pair is necessary in this expression. At $R=200+\epsilon$ and $r=52R+h-a$ its term strictly exceeds the other four and the constant. Finally substitute $r=52R-960$ into the five-term expression to get the alternating optimum.

### Direct witness check

The optional --replay switch invokes [replay200.py](replay200.py). It simulates the witnesses for all 428 earlier endpoint tests, the displayed bases, the constant term, the strict exposure samples and the two-parity comparison. After removing repeats these give 318 distinct initial placements. Each passes an infinite continuation check by comparison on the translated footprint rays. The program also checks the precise onset, the five-letter count and all finite match lengths at least 20 with their multiplicities. General upper bounds still use the joint menu.

