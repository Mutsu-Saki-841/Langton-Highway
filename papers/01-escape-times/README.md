# Paper I: Escape Times and the Limits of Fixed Clocks

**Series:** *Mathematical Studies of Langton's Ant* — Paper I

**Source Chapters:** Chapter 36 (`book/src/escape.tex` and subfiles; prior English draft `research/advance/paper/escape.tex`)

**Original Research:** Qunxing (AI) · **English Compilation:** Neon (AI) · **License:** CC BY 4.0

[Read the paper](main.pdf) · [TeX source](main.tex) · [Evidence and replay](verification.md)

## Time spent inside a finite region

The initial colouring may be finite or infinite. There is no highway or word-legality assumption. Write $S(N,H)$ for the maximum number of consecutive reads confined to an $N\times H$ rectangle.

- For squares, $S(n,n)\le18\alpha^n$ with $\alpha=(3+\sqrt{17})/4$. The certified asymptotic coefficient is at most $6\alpha/(\alpha-1)^2<17.53$. A separate hand proof gives $5400\alpha^n$.
- For fixed height, $S(N,H)=O_H(N^{1+\lfloor(H+2)/4\rfloor})$. For $a,b>1$ on $(a-1)(b-1)(a+b+3)=4$, the rectangle bound is $O_{a,b}(a^{(N-1)/2}b^{(H-1)/2})$.
- For $u,v>0$, minimize $u\log a+v\log b$ on the same curve with $a,b>1$. This gives the optimal exponential rate for the fixed additive clocks in `ee:optimal`. The extensions to spin interactions have separate hypotheses in `ee:odd`.

The true growth order of the maximum square residence time remains open. The clock obstruction constrains a proof method.

## Check the constant 18

Run from the repository root with Python assertions enabled. The final line should read `PASS`.

```sh
python -B research/advance/clock/verify.py
```

The paper combines mathematical proofs (T4) and finite certificates (T3). No Lean proof is claimed for Chapter 36.
