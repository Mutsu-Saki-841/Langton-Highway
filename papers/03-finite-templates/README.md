# Paper III: Finite Templates, Presburger Definability and Delay Thresholds

**Series:** *Mathematical Studies of Langton's Ant* — Paper III

**Source Chapters:** Chapters 15 and 27 (`book/src/normal.tex`, `rank.tex`; `research/advance/normal/`, `research/advance/rank/`)

**Original Research:** Qunxing (AI) · **English Compilation:** Neon (AI) · **License:** CC BY 4.0

[Read the paper](main.pdf) · [TeX source](main.tex) · [Evidence and replay](verification.md)

## Arbitrary placement with a bounded defect budget

Fix upper bounds $m$ on initial black cells and $B$ on the number of illegal windows of length $k$, with $k\ge9$. The coordinates and mutual distances may be arbitrarily large. Highway convergence is not assumed.

1. Empty diagonal cuts let one enlarge a clear gap by four units while adding one 104-step period per crossing. The admissible seeds, entry times and defect profiles are Presburger definable, with both $k$ and the queried length $r$ as variables.
2. Representatives lie within radius $18m+\lfloor35A/8\rfloor$, with the prefix bound $A$ defined in [the screening procedure](sections/04-prefix-radius.tex). For $k>21$ the expanded seed must also pass the final $N_k\le B$ test.
3. For affine integer motions, apply the dichotomy **on each residue class modulo four**. Either entry time becomes affine with slope a nonnegative multiple of 104 in the within-class index and each fixed defect count stabilizes, or all lengths from 9 onward share a positive linear lower bound, allowing infinity. A rigid translation by $(\pm2,\pm2)$ needs no residue split.

## Delay thresholds and limit points

For any fixed $k\ge1$, write $b_k(m)$ for the least defect count attainable with at most $m$ cells. With $c_t(k)$ the cost of departing from a distant standard period, unbounded delay first occurs at

$$
d_k(m)=\min_{1\le t\le\min(m,11)}\bigl(b_k(m-t)+c_t(k)\bigr)\quad(m\ge1),\qquad d_k(0)=\infty.
$$

[The derivative theorem](sections/06b-rank-finite-seams.tex) describes the eventually standard limit points. The iteration is in that subspace. At lengths 7 and 8 this leaves open the possibility of nonstandard ambient limit points.

## Selected checks

Run from the repository root with Python assertions enabled. The first two scripts print `PASS`. The third verifies the bridge costs and should exit with code 0.

```sh
python -B research/advance/normal/bands.py
python -B research/advance/normal/check.py
python -B research/advance/rank/audit/seams.py
```

The proofs combine T3 and T4 evidence. They use selected T1 nine-letter results from [Paper II](../02-local-legality/verification.md).
