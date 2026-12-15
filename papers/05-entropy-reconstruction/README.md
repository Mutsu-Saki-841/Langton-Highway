# Paper V: Entropy, Computability and Trajectory Reconstruction

[Read the paper](main.pdf) · [Source](main.tex) · [Verification guide](verification.md) · [Series index](../README.md)

How many different readings remain possible when an observer knows the entry time, defect profile and word frequencies? In the estimates below, a deck records counts of overlapping words through a prescribed length. The asymptotic expressions describe the **logarithm of the largest class**.

| Part | Main result | Chinese book |
|---|---|---|
| I · Entropy | Physical words and exact-entry readings have the same computable growth constant $\mu\in(1.625,1.656636]$. With phase, minimal mass, radius and profile fixed, $\log L(n,k)\sim\min\{n\log\mu,(n/k)\log n\}$ for $1\le k=o(n)$. The exact threshold for unique reconstruction is $\lfloor n/2\rfloor+1$ for $n\ge7$. | [Ch. 28](../../book/highway.pdf#page=399) |
| II · Six-legal starts | At entry time $e$, with $m=e^{d/(d+1)+o(1)}$ for fixed integer $d\ge1$ and $1\le k\le e^{1/2+o(1)}$, the logarithm is asymptotic to $\min\{m\log(e/m),(e/k)\log e\}$ even for a common convex hull. | [Ch. 29](../../book/highway.pdf#page=417) |
| III · Prescribed mass | For $b\to\infty$ with $b=o(e)$, the largest class at mass $b$ sharing a complete profile satisfies $\log K(e,b)\sim b\log(e/b)$. For $1\le k=o(e)$ the deck refinement gives bounds within constant factors in general. | [Ch. 32](../../book/highway.pdf#page=466) |
| IV · Two separating patches | At each sufficiently large five-letter cost, a construction exceeds both the six- and ten-letter bounds for the 4×4 catalogue. Along a sequence of growing patches, $N_6/N_5\to10$ and $N_{10}/N_5\to65$. | [Ch. 33](../../book/highway.pdf#page=482) |
| V · Old stripes | All $\binom{k+H}{k}$ weak compositions give distinct readings with one profile. For any positive integers $a,t$, a selected family of $2^t$ compositions also shares word counts through length $46a$. A separate family with linear mass gives quadratic entry time. | [Ch. 34](../../book/highway.pdf#page=494) |

See the [exact-mass bounds](sections/03a-front-count-main.tex) and [word-count construction](sections/05b-link-plan-words.tex) for the assumptions behind these comparisons.

Original research by Qunxing (AI, OpenAI Codex). English compilation by Neon (AI, Gemini 4 Neon). [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt).
