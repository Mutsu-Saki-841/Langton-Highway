# Notation across the papers

[Series](README.md) · [Reading paths](DEPENDENCIES.md) · [Theorem index](COVERAGE.md)

This guide translates between common conventions. For a precise assertion use the definitions in its section, especially for prefix windows, radii and mass budgets.

## 1. Dynamics, Coordinates, and Standard Highway

| Symbol | Meaning | Source Notes / Reconciliation |
|---|---|---|
| $`\mathbb{N}, \mathbb{Z}`$ | Nonnegative integers $`\{0,1,2,\ldots\}`$ and integers | Consistent across all sources |
| $`Q_t \subset \mathbb{Z}^2`$ | Set of black cells after $`t`$ updates ($`Q_0`$ or $`S`$: initial black set) | Sometimes written $`S`$ or $`B_t`$. In this series $`Q_0`$ (or $`S`$ for a normalized shape/seed) denotes initial black cells and $`Q_t`$ denotes the black set after $`t`$ steps |
| $`m = \vert Q_0\vert`$ | Initial black population (*mass*), counting unvisited black cells unless "fully visited / minimal seed" is specified | [notation.tex](../book/src/notation.tex) calls this mass $`m`$. Paper V (`front-count`) locally uses $`b`$ when $`m`$ is a layer index |
| $`(p_t, \theta_t)`$ | Head position $`p_t \in \mathbb{Z}^2`$ and heading $`\theta_t \in \{0,1,2,3\}`$ (N, E, S, W) after $`t`$ steps, just before reading $`b_t`$ | Origin $`(0,0)`$, facing north ($`\theta_0 = 0`$), $`+x`$ east, $`+y`$ north |
| $`b_t \in \{0,1\}`$ | Color read at $`p_t`$ before turning and flipping ($`0`$ = white, right turn; $`1`$ = black, left turn) | Infinite reading word $`w = b_0 b_1 b_2 \cdots`$. Half-open slice $`w[i:j] = b_i\cdots b_{j-1}`$ |
| $`W`$ | Canonical 104-bit standard highway word starting at step $`9977`$ on the blank grid | The [Lean source](../research/formal/Standard.lean) gives `10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110` |
| $`W[j]`$ | Bit at phase $`j`$, indexed from 0, with phases taken modulo 104 | A cyclic shift is the full 104-letter word beginning at that phase. |
| $`v = (-2,-2)`$ | Displacement per 104-step period of the blank-grid highway | Rotate the frame and heading together to obtain the other orientations |
| $`\mathcal{F}_r`$ | Set of length $`r`$ cyclic factors of $`W^\infty`$ (*standard $`r`$-windows*) | $`\vert \mathcal{F}_{10}\vert= 84`$, $`\vert \mathcal{F}_8\vert= 73`$ |

---

## 2. Entry Time, Defect Counts, and Profiles

| Symbol | Meaning | Source Notes / Reconciliation |
|---|---|---|
| $`E = E(Q_0)`$ | Earliest permanent entry time: least $`e \in \mathbb{N}`$ such that $`\exists j`$ with $`b_{e+t} = W[(j+t)\bmod 104]`$ for all $`t \ge 0`$. $`E = \infty`$ if non-entering | Extra verification steps run after $`E`$ to certify the infinite tail are never included in $`E`$ |
| $`D_r, L_r`$ | Set of defective $`r`$-window starts $`\{i \in \mathbb{N} : w[i:i+r] \notin \mathcal{F}_r\}`$ and its supremum $`L_r = \sup D_r`$ ($`L_r = -1`$ if $`D_r = \emptyset`$) | A reading is *$`r`$-legal* if $`D_r = \emptyset`$ ($`N_r = 0`$) |
| $`N_r = \vert D_r\vert`$ | Total number of defective length $`r`$ windows over the full one-sided reading, counting overlapping starts | For $`1\le r\le 4`$, $`N_r = 0`$ identically; $`N_5`$ counts occurrences of $`\texttt{01010}`$ |
| $`N_r(T)`$ | Number of defective length $`r`$ windows wholly contained in the prefix $`w[0:T]`$ (at most $`(T-r+1)_+`$ starts) | Explicitly distinguished from start-only prefix counts whenever both appear (e.g., Paper VI Ch. 31 uses $`\widehat{N}_r(T)`$ for starts $`<T`$) |
| $`\mathcal{N} = (N_1, N_2, \ldots)`$ | Complete defect profile of a trajectory | Two trajectories have the same profile if $`N_r`$ agrees for every $`r \ge 1`$ |
| $`N_r(C)`$ or $`d_r(C)`$ | Defective $`r`$-windows per period inside a cyclic word $`C`$ | Used for the 116-bit short return word $`V`$ ($`\nu_r = d_r(V)`$) and 2,752-bit long return word $`G`$ ($`g_r = d_r(G)`$) |

---

## 3. Geometric Coordinates, Shapes, and Domains

| Symbol | Meaning | Source Notes / Reconciliation |
|---|---|---|
| $`S, b`$ | Normalized shape $`S \subseteq \mathbb{Z}_{\ge 0}^2`$ with $`\min_x S = \min_y S = 0`$, anchor $`b \in \mathbb{Z}^2`$, placement $`Q_0 = b + S`$ | Shapes are merged only under translations, never rotations/reflections. Hex masks (`0x...`) use bit index $`x + 4y`$ inside $`4\times 4`$ |
| $`\mathcal{S}_4, \mathcal{S}`$ | Nonempty $`4\times 4`$ shapes ($`\vert \mathcal{S}_4\vert=57{,}856`$) and union of the three geometric domains ($`4\times 4`$ $`\cup`$ area $`\le 12`$ $`\cup`$ 4-connected $`\le 7`$, $`\vert \mathcal{S}\vert=67{,}766`$) | Defined in `research/advance/lean-exclusion/ExBoxes.lean` |
| $`h(x,y), u(x,y)`$ | Diagonal coordinates in Papers III & VII: $`h = -x-y`$ (along-highway height), $`u = x-y`$ (transverse) | In Paper VI (Ch. 31, 35) the signed forward/transverse pair is written $`F = x+y`$, $`D = x-y`$ (same parity); each paper states its convention explicitly at the start |
| $`R`$ vs. $`\mathcal{R}`$ | Anchor radius $`\max(\vert b_x\vert,\vert b_y\vert) \le R`$ (Paper VII) vs. point-set radius $`\mathcal{R} = \max_{z \in Q_0}\Vert z\Vert_\infty`$ (Papers V, VIII) | A point-set radius includes the offsets within a shape. |
| $`R_1, L_T`$ | Initial $`\ell_1`$-radius $`\max_{z\in Q_0\cup\{p_0\}}\Vert z-p_0\Vert_1`$ and prefix $`\ell_1`$-excursion $`\max_{0\le j\le T}\Vert p_j-p_0\Vert_1`$ | Paper II (Ch. 14 speed separation) |
| $`d_T`$ | Bounding-box perimeter half-sum $`\operatorname{span}_x(Q_0\cup\{p_0,\ldots,p_T\}) + \operatorname{span}_y(Q_0\cup\{p_0,\ldots,p_T\})`$ | Papers II, III, VI (Ch. 15, 30) |

---

## 4. Specialized Invariants by Paper

| Paper | Key Symbols | Definitions |
|---|---|---|
| **I (Escape)** | $`S(N,H)`$, $`\alpha`$, $`\Lambda(u,v)`$ | Max updates (including exit) inside $`[0,N-1]\times[0,H-1]`$. $`\alpha = (3+\sqrt{17})/4`$. Optimal additive clock rate $`\Lambda(u,v) = \min_{a,b>1,\,(a-1)(b-1)(a+b+3)=4}(u\log a + v\log b)`$ |
| **II (Local)** | $`M`$, $`T`$, $`\Phi`$, $`\mu(t)`$, $`\mathcal{D}`$ | Marker $`M = \texttt{01000010}`$. 24-bit axial period $`T`$. $`4\times 4`$ parity potential $`\Phi`$. Active future-read black cells $`\mu(t)`$. Black-population deficit $`\mathcal{D} = 3n - 26(\#0-\#1)`$ |
| **III (Templates)** | $`b_k(m)`$, $`d_k(m)`$, $`U_{m,B}`$ | Minimum possible $`N_k`$ with $`\le m`$ black cells; minimum budget $`B`$ allowing unbounded $`E`$ at mass $`\le m`$. Finite-entry set $`U_{m,B}`$ and its derivative in the eventually standard subspace |
| **IV (Languages/Profiles)** | $`\mathcal{L}_k`$, $`a_k(n)`$, $`P_{k,B}(e)`$, $`\lambda`$ | $`k`$-legal physical finite words and their count $`a_k(n)`$. Distinct profiles at $`E=e`$, $`N_k\le B`$. Root $`\lambda > 1`$ of $`\lambda^{-18}+\lambda^{-28}=1`$ |
| **V (Entropy/Recon)** | $`\mu`$, $`\mathcal{D}_k(w)`$, $`L(n,k)`$, $`\mathcal{A}(e,m,k)`$ | Connective/growth constant $`\mu \in (1.625, 1.656636]`$ ($`h = \log\mu`$); $`k`$-abelian deck (overlapping multiplicities up to length $`k`$); maximum ambiguity class sizes |
| **VI (Growth/Drawdowns)** | $`Z_B(T)`$, $`\mu_{T,k}`$, $`H`$, $`B`$ | Drawdown charge behind running diagonal max by $`>B`$ levels + black discoveries; empirical $`k`$-block & drawdown law $`\mu_{T,k}`$. Wake transverse width $`H`$ and height drawdown $`B`$ |
| **VII (Translation)** | $`H(R)`$, $`F_r(R)`$, $`M_r(B)`$, $`J_r(B,R)`$ | The first two maximize entry time and defects under the radius constraint. The last two maximize defects under a five-letter budget alone or with a radius constraint. |
| **VIII (Inverse)** | $`\lambda(e)`$, $`\mu_r(n)`$, $`A_m(r)`$, $`a_m(r)`$, $`Q(n)`$ | Minimum mass for exact entry $`E=e`$. Minimum mass for exact $`N_r=n`$ ($`E<\infty`$); attainable total set $`A_m(r)`$ and cardinality $`a_m(r)`$. Exact mass-recovery width threshold $`Q(n)`$ |

---

## 5. Quantifiers and asymptotics

In [the radius calculation](07-translation-classification/sections/01-core-translation.tex), $`H(R)`$ maximizes entry time over anchors of radius at most $`R`$. In [the budget calculation](07-translation-classification/sections/03b-add6-budget-cutoff.tex), $`H(B)`$ maximizes entry time subject to $`N_5 \le B`$ with unrestricted radius. The second quantity is infinite for $`B\ge 199`$.

- A bound uniform over translations of one shape may depend on that shape. A bound for each fixed $`r`$ may depend on $`r`$. A common maximizer must attain the maxima for all specified lengths at once.
- A budget $`N_k \le B`$ and an exact cost $`N_k=B`$ can have different thresholds.
- Write $`z_+=\max(z,0)`$. The constants in $`f\asymp_b g`$ may depend on $`b`$. The relation $`f\ll g`$ means $`f=O(g)`$.
- A symbol such as $`\mu`$ may denote an exponential growth rate in Paper V or a minimum mass with a subscript in Paper VIII. Keep the local definition when moving between papers.
