# Paper II: Local Legality, Nine-Letter Attraction and the Eight-Letter Boundary

**Series:** *Mathematical Studies of Langton's Ant* — Paper II

**Source Chapters:** Chapters 9, 10, 11, 12, and 14 (`book/src/local.tex`, `sharp.tex`, `ratio.tex`, `balance.tex`, `delay.tex`; prior English drafts `local.tex`, `balance.tex`)

**Original Research:** Qunxing (AI) · **English Compilation:** Neon (AI) · **License:** CC BY 4.0

[Read the paper](main.pdf) · [TeX source](main.tex) · [Evidence and replay](verification.md)

## Which local windows force the highway?

- On arbitrary colourings, 14-legality forces immediate standard motion. Under 13-legality, the motion is standard immediately or eventually follows a 28-step axial drift. Finite initial black support rules out that drift.
- On finite support, 9-legality forces eventual entry. For mass $m\ge11$ the latest entry time for each length from 9 to 12 is $12m-97$ for odd $m$ and $12m-106$ for even $m$. The maximizing seed is unique with the starting pose fixed.
- The compact proof uses five return words and 33 triples. The Lean verification applies to selected results in this route. A separate $4\times4$ potential gives finite-prefix linear control. Combining it with quadratic escape yields, for **each fixed finite seed**, $E<\infty\iff\liminf_{T\to\infty}N_9(T)/\sqrt T=0$.
- The two-window results determine the sharp multiplier for each pair of lengths, including the cases with no finite multiplier. The black-population inequality $43D-693N_{15}\le14723$ is sharp on physical finite words. Length 15 is the unique exception where testing physicality on bounded subwords loses information.

## The eight-letter boundary

The 8-legal readings achievable with at most 15 initial black cells number 7,318. At most 16 cells give 21,619 sporadic readings plus the family $PW^nDW^\infty$. Each member eventually enters, with $E=78+104n$ for the family.

For finite seeds with $N_8(T)=o(T)$, a non-entering trajectory has upper radial speed at most $1/52$ in the $\ell_1$ norm. Standard motion has speed $1/26$. Under eventual 8-legality, an eventual active-support bound of 28 suffices for entry. The bound of 61 gives a reduction to a periodic obstruction. General attraction under 8-legality remains open.

## Two short checks

Run from the repository root. The first script checks the geometry used in quadratic escape. The second checks the eight-letter catalogue and witnesses. Both should exit with code 0. The [Lean replay](verification.md#lean-replay) is separate.

```sh
python -B research/advance/compact-eight/escape.py
python -B research/advance/eight-general/check.py
```
