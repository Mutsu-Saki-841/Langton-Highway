# Paper VI: Spatial Growth, Diagonal Drawdowns and Limiting Laws

**Series:** *Mathematical Studies of Langton's Ant* — Paper VI

**Source Chapters:** Chapters 30, 31, and 35 (`book/src/area.tex`, `front.tex`, `wakes.tex`, `add35.tex`; prior English draft `front.tex`)

**Original Research:** Qunxing (AI) · **English Compilation:** Neon (AI) · **License:** CC BY 4.0

[Read the paper](main.pdf) · [TeX source](main.tex) · [Evidence and replay](verification.md)

## Spatial constraints on the ant

- **Visit packing, Chapter 30.** For a finite region $Q$, the number of visits is at most $\frac{13}{3}|Q^{+7}|+130935(N_{21}+1)$, even on arbitrary colourings. An 8-legal family realizes the sharp leading coefficient. For finite seeds and $T\le E$, the enclosing box satisfies $15(d_T-d_0)\le7N_{21}(T)+148$.
- **Drawdowns, Chapter 31.** Charge one unit per read more than $B$ levels below the running diagonal maximum and per initially black site discovered. The time bound is linear at $B=7$, quadratic at $B=8$, and unbounded even for bounded charge at $B=9$. Sublinear charge at 8 forces a unique limiting law of reading blocks. For the joint reading and drawdown law, every nonempty compact connected subset of the limiting triangle occurs as an accumulation set.
- **Translation rays, Chapter 35.** Successive local limits at the two ends give three alternatives for the normalized rigid ray $Y+n(-2,-2)$. On disjoint standard-stripe backgrounds, heading-restoring periodic tails with upward drift and zero transverse drift must be $W$ for $H+B\le20$. At $H+B\le21$, only $W$ and $V$ remain, and cyclic 5-legality excludes $V$.

The [first exceptional block theorem](sections/03c-add35-firstexception.tex) concerns translations of one fixed shape with complete readings of a prescribed concatenation form, all exponents diverging, bounded $N_8$ and unbounded $N_9$. The primitive root $C$ of the first cyclically 9-defective repeated block satisfies $|C|\ge186$, $H+B\ge32$ and $(H,B)\ne(22,10)$. On white input the length bound is 236.

## Selected checks

Run from the repository root. The first two scripts print `PASS`. The last reports short-period and reach checks and should exit with code 0.

```sh
python -B research/advance/area/growth.py
python -B research/advance/five-other/ports.py
python -B research/advance/strips/eight/check_wakes.py
```

The results combine T3 computations with T4 proofs. The large old-wake searches have [separate logs and replay status](verification.md#old-wake-searches).
