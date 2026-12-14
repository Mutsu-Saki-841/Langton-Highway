# Audit record and archive inventory

The completed calculation concerns the translated nonempty square masks defined in [THEOREM.md](THEOREM.md). All replay and arithmetic checks below were run on 13 December 2026. The [reproduction guide](README.md) gives commands for a fresh calculation.

## Archive inventory

The folder `advance/budget` contains 23 Python programs, four C++17 sources, seven Markdown documents, 44 files in `data/` and four manifests. The 78 code, documentation and data files have one entry each in both content manifests. All recorded paths are relative to the `langton-three` root.

| Manifest | Contents |
|---|---|
| [SHA256SUMS](SHA256SUMS) | Exact file bytes for every budget source, document and published data file |
| [SHA256-PLAIN](SHA256-PLAIN) | The same list with gzip-compressed CSV files compared after decompression |
| [SHA256-INPUTS](SHA256-INPUTS) | 17 files used from the archived census, the trajectory tools, the strip calculation and the all-window observer |
| [SHA256-SURFACE](SHA256-SURFACE) | Three published global tables used for the additional comparison below |

The four manifests exclude their own contents. Intermediate data, executables and raw replay logs are omitted. The [fast decoder](decode.py) can be used separately with [its compact table](data/decoder.csv.gz) of 6581 records in 236212 bytes. The decoder table has SHA-256 `fc17948a5761b84b3f44b7bc6243bf46701a94bdb5f7578e4c4d67c020f36bd4`. See the [complete example outputs](EXAMPLES.md).

## Two complete trajectory checks

The first program [budget.cpp](budget.cpp) restores a blank first-contact prefix using [the archived audit board](../../audit/check.cpp). The independent [review.cpp](review.cpp) uses the original [census engine](../../census.cpp) from time zero. Both tests require the same mathematical active-set and ordered-strip reductions. The two programs use different trajectory implementations and different methods of checking the finite bounds.

| Item | Verified count |
|---|---:|
| Normalized masks | 57,856 |
| Near active placements | 210,200,761 |
| Far prefixes before certified rays | 2,939 |
| Ordinary ray roots | 1,832,942 |
| Positive ray roots | 27 |
| Active representatives | 212,036,669 |
| Sum of first aligned certificate times plus 104 | 3,404,660,693,189 |
| Trajectory updates after first-contact restoration | 1,451,581,010,124 |
| Tight records and positive roots matched by the second program | 27,032 |
| Exact costs occupied among the representatives | 5,139 |

The second check accepted every certificate and every co-winner in the reductions. The independently calculated frequencies agree separately by cost and placement type. It verified all 1,832,969 ray records and the order-aligned five-through-nine count sidecar. The per-unit counts are in [review-units.csv](data/review-units.csv). The full witness list in [representatives.csv.gz](data/representatives.csv.gz) includes 22,217 isolated points, 4,788 ordinary roots and all 27 positive roots. The aligned update totals above exclude separate checks of strip histories.

A 25-mask repeat was byte-identical across worker counts. The negative tests rejected a modified ray count, a changed onset, a missing maximizing identity and an extra nonexistent identity. A separate Python replay verified 847 distinct placements in the short frontiers, onset bounds and alternate caps.

## High-cost inventory and inverse checks

The targeted screen covered 2352 near mask groups and 148 far mask groups, with 8,559,179 near trajectories and 4893 far trajectories. The smaller verification mode then replayed the inventory identities and the far starts of their masks. It found exactly 6415 isolated high points and 139 ordinary roots. The counts matched the complete frequency tables at every cost. The high scan contains no inference from a sample of the candidate masks.

* Direct profile playback covered all 6415 isolated high points and levels zero through nine of each of the 139 ordinary rays. These data and the positive coefficients regenerate [decoder.csv.gz](data/decoder.csv.gz).
* The [equal-onset calculation](HIGH.md) found 16 unordered pairs. An independent integer expansion of the profiles verified their equality intervals with 6,581,443 pointwise comparisons through saturation. Direct simulation reconstructed the 24 distinct placements involved.
* Among the 2966 isolated records on high finite fibres, adding the eligible long point at each cost gave 4908 pairs outside the first 17 ranks. The pointwise check made 29,723,170 comparisons, resolving 623 colliding pairs. Independent direct replay verified all 930 distinct placements in the collisions.
* The decoder passed ten complete command-line examples, an invalid-domain check, 7191 round trips and a separate 5001-digit input through the command line.

## Checks against the all-window calculation

The raw cross-check used all 16 near units. Together they gave 57,948 exact-cost bins across units, 3184 low-cost onset comparisons and 22,800 alternate maxima excluding the proposed target. Every comparison passed, including the selected coordinates. After restoring the positive roots, all finite-representative onset peaks and their canonical witnesses agreed.

The production [global profiles](../global/data/profiles.csv) contain 1268 rows. The [index](../global/data/index.csv) changes at 1061 budgets. The [short table](../global/data/short.csv) has 7999 data rows. The following two commands both passed.

```sh
python -B advance/budget/crosscheck.py --raw tmp/advance-root
python -B advance/budget/crosscheck.py
```

The published comparison matched all 1437 short-window budget rows and the selected identities, all 199 finite at-most onset optima and their selected witnesses, and every value at budgets below 199 from length 6 through 567 and along the remaining constant tails. For lengths beyond the original short-window audit, the two reductions use the same raw long-profile observations.

The [common-optimizer calculation](ALL-LENGTHS.md) reconstructed 766 low-cost witness trajectories from time zero. A separate calculation started with the 207 exact-cost onset maximizers, reconstructed the words and compared each one through joint saturation. Both methods gave the same 12 at-most successes, 15 low exact successes, and the same minimal loss sets for finite testing.

## Scope of verification

The claims concern only the stated square and all its integer translations. The inactive region is treated by its common blank word. No finite replay by itself proves continuation for infinitely many translations or windows. The unbounded claims use the ordered-strip and excursion arguments of the [main proof](../../paper/langton.tex) and the [strip supplement](../strips/STRIPS.md). The separate notes state exactly where each reduction is used.
