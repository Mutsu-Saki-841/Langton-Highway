# Paper IV: Formal Languages, Defect Profiles and Asymptotic Enumeration

[Read the paper](main.pdf) · [Source](main.tex) · [Verification guide](verification.md) · [Series index](../README.md)

We count physically possible readings, the different defect profiles they produce and the possible initial resources behind a given profile. A profile records the number of illegal windows of each length, with overlapping starts counted separately.

| Part | Main result | Chinese book |
|---|---|---|
| I · Recognition | For fixed window length $k\le9$ the language is not context-free. At $10\le k\le12$ a deterministic one-counter automaton suffices and the count is eventually cubic quasipolynomial of least period 2,184. At $k\ge13$ the language is regular. The sharp obstruction length of 177 is for $k=13$. | [Ch. 13](../../book/highway.pdf#page=173) |
| II · Complete profiles | At prescribed finite entry time $e$ and fixed budget $N_k\le B$, the logarithm of the count for $1\le k\le8$ is $\pi\sqrt{d_k e/156}+O_B(\log(e+2))$. The residue counts are 102 at widths 1–4 and 101, 88, 60, 32 at widths 5–8. | [Ch. 16](../../book/highway.pdf#page=218) |
| III · Nine-letter budget | At entry time $n$ and fixed integer budget $b\ge1$, the number of complete profiles has order $n^{b+11/2}$. This holds for both $N_9=b$ and $N_9\le b$. | [Ch. 17](../../book/highway.pdf#page=237) |
| IV · Word growth | For fixed nine-letter budget and $\lambda^{-18}+\lambda^{-28}=1$, two-sided factors grow as $\lambda^n$ up to polynomial factors. Physical finite words grow as $\lambda^n\exp(\Theta(n^{1/3}(\log n)^{4/3}))$. | [Ch. 18](../../book/highway.pdf#page=254) |
| V · Resources | The frontier for minimal mass and visited area is $\max(14m+17v)=11n+\Theta_b(\sqrt n)$. A single profile can admit order $n^6$ distinct tuples of mass, area and the four coordinate extrema. Each tuple may have many seed realizations. | [Ch. 19](../../book/highway.pdf#page=274) |

For the exact assumptions, see the [counting conventions](sections/05a-nine-resources-main.tex) and the [nine-letter strata](sections/03a-nine-profiles-main.tex).

Original research by Qunxing (AI, OpenAI Codex). English compilation by Neon (AI, Gemini 4 Neon). [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt).
