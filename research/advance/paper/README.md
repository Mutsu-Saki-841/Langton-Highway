# Companion manuscripts

These 21 research manuscripts accompany the Chinese synthesis. They share data, algorithms and proofs. Chapter numbers below identify the closest treatment, and do not imply that the two versions have identical coverage. The integrated thesis and the audit specify the scope of the second edition. The first English article shipped as `output/pdf/langton.pdf` belongs to the earlier base release.

The manuscripts are drafts for review. OpenAI Codex assisted in the research, formal proofs, verification, software and writing. The manuscripts have not undergone independent external peer review.

| Chinese chapters | PDF | Main source |
|---|---|---|
| 1–8 | [Translation classification and thresholds](../../output/pdf/companions/translation.pdf) | [translation.tex](translation.tex) |
| 9–10 | [Nine-letter legality and exact entry](../../output/pdf/companions/local.pdf) | [local.tex](local.tex) |
| 12 | [Bounds on the black population](../../output/pdf/companions/balance.pdf) | [balance.tex](balance.tex) |
| 13 | [Memory and finite readings](../../output/pdf/companions/language.pdf) | [language.tex](language.tex) |
| 16 | [Complete defect profiles](../../output/pdf/companions/profiles.pdf) | [profiles.tex](profiles.tex) |
| 17 | [Profile growth at fixed nine-letter budget](../../output/pdf/companions/nine-profiles.pdf) | [nine-profiles.tex](nine-profiles.tex) |
| 18 | [Entropy, growth and recognition](../../output/pdf/companions/nine-words.pdf) | [nine-words.tex](nine-words.tex) |
| 19 | [Mass, area and seed ambiguity](../../output/pdf/companions/nine-resources.pdf) | [nine-resources.tex](nine-resources.tex) |
| 20 | [Two-site partition and onset costs](../../output/pdf/companions/few.pdf) | [few.tex](few.tex) |
| 21 | [Exact defect totals at short widths](../../output/pdf/companions/prices.pdf) | [prices.tex](prices.tex) |
| 22 | [Three-cell cascades](../../output/pdf/companions/cascade.pdf) | [cascade.tex](cascade.tex) |
| 23 | [Recovering the entry time](../../output/pdf/companions/diagonal.pdf) | [diagonal.tex](diagonal.tex) |
| 24 | [Four cells suffice above a sharp target threshold](../../output/pdf/companions/prescribe.pdf) | [prescribe.tex](prescribe.tex) |
| 25 | [Fifty window lengths](../../output/pdf/companions/tests.pdf) | [tests.tex](tests.tex) |
| 26 | [The number of attainable totals](../../output/pdf/companions/scale.pdf) | [scale.tex](scale.tex) |
| 28 | [Entropy and reconstruction](../../output/pdf/companions/reconstruct.pdf) | [reconstruct.tex](reconstruct.tex) |
| 29 | [Sparse reconstruction](../../output/pdf/companions/sparse.pdf) | [sparse.tex](sparse.tex) |
| 31 | [Diagonal drawdowns and transverse sweeps](../../output/pdf/companions/front.pdf) | [front.tex](front.tex) |
| 32 | [Prescribed mass and entry time](../../output/pdf/companions/front-count.pdf) | [front-count.tex](front-count.tex) |
| 33 | [Two separating patches](../../output/pdf/companions/turns.pdf) | [turns.tex](turns.tex) |
| 36 | [Escape times](../../output/pdf/companions/escape.pdf) | [escape.tex](escape.tex) |

## Compilation

Use the supplied vector figures. Run Tectonic in this directory with the chosen main source, for example `tectonic --keep-logs local.tex`. The shared preamble `article.tex` is an input file. Initial setup may require downloading TeX packages. Build in a working copy or give `-o` an existing directory. The proofs and data checks run separately. See [the review index](../../START-HERE.md) and [the audit](../../review/AUDIT.md).

Some additional results are given directly in Chinese with stand-alone mathematical notes, code or formal proofs in adjacent directories. In particular the complete two-width conversion is in `../area/ratio/`, the 16-cell classification in `../eight-general/`, delay thresholds in `../rank/`, and the old-wake calculations in `../five-other/` and `../wakes/`.
