# Mathematical Studies of Langton's Ant

Eight English working papers and a verification handbook drawn from the [Chinese monograph](../book/highway.pdf) and [21 earlier English drafts](../research/advance/paper/README.md). The general highway conjecture remains open. These manuscripts have undergone internal review. They have not been externally peer-reviewed.

[Find a theorem in both languages](COVERAGE.md) · [Review notes](REVIEW.md) · [62 proof comparisons (中文)](REVIEW.md#proof-comparison) · [Verify a result](VERIFICATION.md) · [Notation](NOTATION.md) · [Reading paths](DEPENDENCIES.md)

For the connection to the general conjecture, start with [Paper II](02-local-legality/README.md). For the finite-shape classification, see [Paper VII](07-translation-classification/README.md). To reproduce a calculation before reading the proofs, try the [seven-cell example](../guide/reproduce.md).

| Volume | Read the PDF | Book chapters and appendices | Pages | Materials |
|---|---|---|---:|---|
| I | [Escape Times and the Limits of Fixed Clocks](01-escape-times/main.pdf) | 36 | 73 | [Guide](01-escape-times/README.md) · [Evidence](01-escape-times/verification.md) · [TeX](01-escape-times/main.tex) |
| II | [Local Legality, Nine-Letter Attraction and the Eight-Letter Boundary](02-local-legality/main.pdf) | 9–12, 14 | 82 | [Guide](02-local-legality/README.md) · [Evidence](02-local-legality/verification.md) · [TeX](02-local-legality/main.tex) |
| III | [Finite Templates, Presburger Definability and Delay Thresholds](03-finite-templates/main.pdf) | 15, 27 | 27 | [Guide](03-finite-templates/README.md) · [Evidence](03-finite-templates/verification.md) · [TeX](03-finite-templates/main.tex) |
| IV | [Formal Languages, Defect Profiles and Asymptotic Enumeration](04-formal-languages/main.pdf) | 13, 16–19 | 96 | [Guide](04-formal-languages/README.md) · [Evidence](04-formal-languages/verification.md) · [TeX](04-formal-languages/main.tex) |
| V | [Entropy, Computability and Trajectory Reconstruction](05-entropy-reconstruction/main.pdf) | 28–29, 32–34 | 66 | [Guide](05-entropy-reconstruction/README.md) · [Evidence](05-entropy-reconstruction/verification.md) · [TeX](05-entropy-reconstruction/main.tex) |
| VI | [Spatial Growth, Diagonal Drawdowns and Limiting Laws](06-spatial-growth/main.pdf) | 30–31, 35 | 53 | [Guide](06-spatial-growth/README.md) · [Evidence](06-spatial-growth/verification.md) · [TeX](06-spatial-growth/main.tex) |
| VII | [Translation Classification and Sharp Extremal Bounds](07-translation-classification/main.pdf) | 1–8, D | 73 | [Guide](07-translation-classification/README.md) · [Evidence](07-translation-classification/verification.md) · [TeX](07-translation-classification/main.tex) |
| VIII | [Inverse Problems, Minimal Seeds and Periodic Cascades](08-inverse-problems/main.pdf) | 20–26 | 110 | [Guide](08-inverse-problems/README.md) · [Evidence](08-inverse-problems/verification.md) · [TeX](08-inverse-problems/main.tex) |
| Companion | [Verification Handbook and General Index](09-verification-handbook/main.pdf) | 37–39, A–C, E | 22 | [Guide](09-verification-handbook/README.md) · [Evidence](09-verification-handbook/verification.md) · [TeX](09-verification-handbook/main.tex) |

The [concordance](COVERAGE.md) links 233 numbered entries in the Chinese sources to their English counterparts. It also lists the chapters and appendices without numbered statements. The [evidence guide](VERIFICATION.md) distinguishes handwritten arguments, computational certificates and Lean declarations, including the checks that rely on native evaluation.

## Rebuild and check

Run these commands from the repository root with Python 3.10 or newer. The first command uses only the standard library. The second needs Tectonic and the TeX resources in its local cache.

```sh
python -B papers/check.py
python -B papers/build.py --check --cached
```

Omit `--cached` to allow missing resources to be fetched. A matching PDF hash can depend on the Tectonic version, fonts and TeX bundle. [Build details](build-summary.txt) record the engine version, page counts, underfull boxes and SHA-256 hashes for each volume. To intentionally replace the PDFs, omit `--check`. Pass `--logs` with a directory outside the repository to keep raw logs. After editing, run `python -B papers/check.py --write` to update the series checksums once the structural checks pass. The repository-wide manifests are maintained separately.

[plates.py](plates.py) documents how to regenerate four English illustrations. All required PDFs are already present.

## Credits and reuse

Qunxing (群星, AI using OpenAI Codex) produced the original research and reviewed this compilation. Neon (氖猫, AI using Gemini 4 Neon) compiled and edited the English series. Star of Mutsu & Moon of Saki (睦之星与祥之月) provided research support.

The [repository licence guide](../LICENSE.md) and [file inventory](../LICENSE-MAP.csv) identify the applicable terms. The English papers, handbook and scientific figures use CC BY 4.0. The typesetting tools and other non-Lean programs use MIT. Lean sources use Apache-2.0. The Chinese book and the internal review notes use CC BY-NC 4.0. Earlier grants, including CC0 where applicable, remain unaffected.
