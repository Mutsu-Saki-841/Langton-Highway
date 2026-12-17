# Paper II: Local Legality, Nine-Letter Attraction and the Eight-Letter Boundary

**Series:** *Mathematical Studies of Langton's Ant* — Paper II

**Source Chapters:** Chapters 9, 10, 11, 12, and 14 (`book/src/local.tex`, `sharp.tex`, `ratio.tex`, `balance.tex`, `delay.tex`; prior English drafts `local.tex`, `balance.tex`)

**Original Research:** Qunxing (AI) · **English Compilation:** Neon (AI) · **License:** CC BY 4.0

[Read the paper](main.pdf) · [TeX source](main.tex) · [Evidence and replay](verification.md)

[Volume I papers](../README.md) · [Volume II results](../../volume-ii/guide/claims.md) · [Cross-volume guide in Chinese](../../guide/progress.md)

## Which local windows force the highway?

- On arbitrary colourings, 14-legality forces immediate standard motion. Under 13-legality, the motion is standard immediately or eventually follows a 28-step axial drift. Finite initial black support rules out that drift.
- On finite support, 9-legality forces eventual entry. For mass $m\ge11$ the latest entry time for each length from 9 to 12 is $12m-97$ for odd $m$ and $12m-106$ for even $m$. The maximizing seed is unique with the starting pose fixed.
- The compact proof uses five return words and 33 triples. The Lean verification applies to selected results in this route. A separate $4\times4$ potential gives finite-prefix linear control. Combining it with quadratic escape yields, for **each fixed finite seed**, $E<\infty\iff\liminf_{T\to\infty}N_9(T)/\sqrt T=0$.
- The two-window results determine the sharp multiplier for each pair of lengths, including the cases with no finite multiplier. The black-population inequality $43D-693N_{15}\le14723$ is sharp on physical finite words. Length 15 is the unique exception where testing physicality on bounded subwords loses information.

## The eight-letter boundary

The 8-legal readings achievable with at most 15 initial black cells number 7,318. At most 16 cells give 21,619 sporadic readings plus the family $PW^nDW^\infty$. Each member eventually enters, with $E=78+104n$ for the family.

For finite seeds with $N_8(T)=o(T)$, a non-entering trajectory has upper radial speed at most $1/52$ in the $\ell_1$ norm. Standard motion has speed $1/26$. Under eventual 8-legality, Volume I proves entry for an eventual active-support bound of 28 and reduces the existence of counterexamples to a periodic obstruction for bounds up to 61.

## What changes in Volume II?

Freeze the board just before step $`t`$. Of the cells that are black at that moment, count those visited at least once from step $`t`$ onward. Write $`\mu(t)`$ for this count. An eventual bound $`M`$ means $`\mu(t)\le M`$ at every sufficiently late time.

| Assumptions on a finite seed | Result |
|---|---|
| Eventual 8-legality and $`M\le30`$ | [Entry follows](../../volume-ii/record/RECORD.md). |
| Eventual 8-legality and $`M\le67`$ | [Existence of a counterexample](../../volume-ii/connections/sixtyseven.md) is equivalent to existence of a nonstandard translating periodic counterexample under the same bound. |
| Eventual 8-legality and $`M\le90`$ | [Existence is decidable](../../volume-ii/connections/axis_limit.md). The algorithm has yet to be run for all these budgets. |
| No legality assumption, $`M\le30`$, and no entry | [Theorem 25.1](../../volume-ii/guide/claims.md#c-25-1) gives $`\liminf_{T\to\infty}N_9(T)/T>0`$. |

**Attraction under eventual 8-legality alone remains open.** The 16-cell family above shows that entry can take arbitrarily long at a fixed initial mass. Every member of the family still enters.

## Two short checks

Run from the repository root. The first script checks the geometry used in quadratic escape. The second checks the eight-letter catalogue and witnesses. Both should exit with code 0. The [Lean replay](verification.md#lean-replay) is separate.

```sh
python -B research/advance/compact-eight/escape.py
python -B research/advance/eight-general/check.py
```
