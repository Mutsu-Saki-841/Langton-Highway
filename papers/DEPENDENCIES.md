# Reading paths and shared results

[Series](README.md) · [Concordance](COVERAGE.md) · [Evidence guide](VERIFICATION.md)

The papers can be read by topic. When a proof imports a result, follow the indicated argument and its hypotheses. A comparison between two chapters does not by itself create a proof dependency.

## How the main arguments fit together

| Start with | Follow the argument | Where to check the input |
|---|---|---|
| [I. Finite rectangles](01-escape-times/README.md) | Exit from a prescribed finite region is unconditional. Being outside that region does not certify entry into a highway. | [Strip recurrence](01-escape-times/sections/02-rect.tex) and [clock certificates](01-escape-times/verification.md) |
| [II. General entry tests](02-local-legality/README.md) | Combine local control of longer windows with the finite-prefix box estimate. The proof in II includes the estimate for prefixes up to entry. It requires no compact-shape census. | [Local definitions](02-local-legality/sections/01-intro.tex) and [quadratic bound](02-local-legality/sections/07b-delay-front-active.tex) |
| [III. Fixed budgets on the full plane](03-finite-templates/README.md) | Nine-letter control bounds the finite part of the search. Empty cuts and the seam analysis then handle arbitrarily large gaps. | [Imported results](03-finite-templates/sections/01-intro.tex) and [delay examples in II](02-local-legality/sections/07a-delay-class.tex) |
| [IV. Legal languages and profiles](04-formal-languages/README.md) | Local window constraints lead to different recognition problems. Counting words, counting complete profiles and counting profiles at a fixed budget require distinct arguments. | [Paper II checks](02-local-legality/verification.md) and [Paper IV counting checks](04-formal-languages/verification.md) |
| [V. Distinguishing histories](05-entropy-reconstruction/README.md) | Compare words that agree on specified observations. Fix the precise deck, geometric constraints and initial mass before using an ambiguity bound. | [Bridge encoding](05-entropy-reconstruction/sections/reconstruct-bridge.tex) and [two-patch formulas](05-entropy-reconstruction/sections/04a-turns-main.tex) |
| [VI. Geometry before entry](06-spatial-growth/README.md) | The local packing estimates use the finite-prefix variables. The two-sided ray analysis invokes first contact and standard-strip geometry. | [Local packing](06-spatial-growth/sections/01a-area-pack.tex), [wake reduction](06-spatial-growth/sections/03a-wakes-cross-narrow.tex), [V](05-entropy-reconstruction/verification.md) and [VII](07-translation-classification/verification.md) |
| [VII. Compact shapes at arbitrary translations](07-translation-classification/README.md) | Reduce first contact to finitely many points and rays. Strip insertion extends a witness. A separate coverage proof controls every allowed placement. | [Translation argument](07-translation-classification/sections/01-core-translation.tex) and [formal scope](07-translation-classification/verification.md) |
| [VIII. Inverse problems](08-inverse-problems/README.md) | Combine explicit seeds with proofs ruling out cheaper possibilities. The radius of a point set and the radius of a translated anchor are different constraints. | [Exact-cost checks](08-inverse-problems/verification.md) and [open cases](08-inverse-problems/sections/05a-prescribe-main.tex) |

## Three questions to keep separate

1. Does a given finite computation extend to an infinite orbit? Check a continuation or strip certificate.
2. Does a witness attain a stated value? Inspect its seed, phase, correction terms and replay.
3. Is that value optimal throughout the domain? Find the independent upper or lower bound, including its coverage argument.

The [handbook](09-verification-handbook/README.md) describes the calculations and dependencies. The [original 21 drafts](../research/advance/paper/README.md) retain their own numbering.
