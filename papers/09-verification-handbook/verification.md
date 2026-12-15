# Checking the handbook

[Handbook PDF](main.pdf) · [Chapters and appendices](../COVERAGE.md) · [Evidence guide](../VERIFICATION.md)

| Subject | Source to inspect | Scope |
|---|---|---|
| Computation | [Chapter 37](../../book/src/verification.tex) · [Census comparison](../../research/review/census.py) | The ordinary comparison reads existing records. Rebuilding trajectories requires the separate large computation. |
| Formal verification | [Chapter 38](../../book/src/audit-new.tex) · [Exclusion report](../../research/advance/lean-exclusion/AXIOMS.tsv) · [Radius report](../../research/advance/lean-radius/FULL-AXIOMS.tsv) | Count native dependencies by declaration. The reduced kernel build has fewer hypotheses discharged. |
| Conclusions | [Chapter 39](../../book/src/conclusion.tex) · [Paper II](../02-local-legality/verification.md) | The conditional criteria leave the general conjecture open. |
| Appendix A | [Standalone check](sections/05-appA-fivebit.tex) · [Original example](../../research/output/seven.py) | A finite simulation checks the observed counts. Infinite continuation requires a separate argument. |
| Appendix B | [Short-window table](sections/06-appB-params.tex) · [Input CSV](../../research/data/long-law.csv) | Run `python -B papers/check.py` from the repository root to compare all 100 triples. |
| Appendix C | [Commands](sections/07-appC-reproduce.tex) · [Receipts](../../research/review/receipts.tsv) | The 173 routine checks are distinct from the full Lean builds and census. |
| Appendix E | [Worked examples](sections/08-appE-examples.tex) · [Book source](../../book/src/addE.tex) | Check the cut, the separating patches and the extra six-bit defect. |

Appendix D appears in [Paper VII](../07-translation-classification/README.md). The [original audit](../../research/review/AUDIT.md) describes the earlier edition.
