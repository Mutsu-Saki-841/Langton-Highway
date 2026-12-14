# Lean proof of the witness families

All 34 modules use Lean 4.30.0 and the standard library. They import no external library, read no census output and use no generated object files in the release. The C++ enumeration is a separate layer of evidence.

## Rebuild

From the project root, with Python 3.10 or later and the Lean 4.30.0 executable on the path, run

```sh
python formal/check.py
```

Alternatively pass `--lean PATH_TO_LEAN`. The checker copies just the Lean sources to an empty temporary directory, sets `LEAN_PATH` to that directory, orders imports and builds every file from source. It then runs [Audit.lean](Audit.lean), which prints the dependencies of the main theorems. Compare the included [audit.txt](audit.txt). Use `--log my-audit.txt` to keep a fresh log. A successful run ends with `PASS. 34 modules built from source in an empty directory.`

The rebuild is the validation step. The text scan in the driver is an extra safeguard against accidental placeholders. The main proof structure and trust dependencies can also be inspected directly in the Lean sources.

## Reading the statements

All theorem names below have prefix `Langton.`. A finite seed gives the complete initial tape on the integer plane. White is `false` and a right turn. Black is `true` and a left turn. Head directions 0 through 3 mean north, east, south and west. The initial history is 1, a sentinel indicating no earlier reads.

[Ant.lean](Ant.lean) defines the step and read convention. [Standard.lean](Standard.lean) gives the 104-letter reference word. [Seven.lean](Seven.lean) defines `StandardFrom`, allowing any cyclic phase from the stated time forever. `TotalDefects` counts starts of nonstandard ten-letter windows with overlap. `Motif.defects s r N` counts bad starts $0,\ldots,N-1$ on the untruncated trajectory. `Motif.Total` records stabilization of the count of `01010` occurrences. The equality with the length-five count is a theorem.

| Statement | Where to look |
|---|---|
| Every period of the reference word is a multiple of 104. On the blank grid, a suffix from $m$ has positive period $p$ exactly when $m\ge9977$ and $104\mid p$. The displacement is $(-2,-2)$, $N_5=199$ and $N_{10}=4542$. | [BlankPeriod.lean](BlankPeriod.lean), [Blank.lean](Blank.lean), `Blank.periodic_iff`, `Blank.displacement`, `Blank.total5`, `Blank.total10` |
| Insertion with a terminal state on either side of a strip, exact weighted sums and perpetual suffixes. | [Pump.lean](Pump.lean), [WidePump.lean](WidePump.lean), [Continuation.lean](Continuation.lean), `pump`, `pumpRight`, `Cert.Data.certify` |
| A connected seven-cell family inside $3\times4$, its exact earliest onset, unbounded length-ten defects and exact five-bit counts. | [Seven.lean](Seven.lean), [Motif.lean](Motif.lean), `seven`, `unbounded_connected`, `Motif.seven_total` |
| All 17 short exceptional rays with exact $E,N_{10}$, common future, identical strip logs and 24 permanent black cells per copy. | [Short.lean](Short.lean), [ShortVisits.lean](ShortVisits.lean), [ShortBands.lean](ShortBands.lean), `Short.exact_all`, `Short.common_future26`, `Short.band`, `Short.band_counts`, `Short.bandInk_spec`, `Short.bandInk_size`, `Short.bandInk_nodup` |
| The five-cell long family with ten residues, including its isolated index 7. Exact $E,N_{10}$ and all constant-increment strides on any tail. | [Deep.lean](Deep.lean), [AffinePeriod.lean](AffinePeriod.lean), `Deep.five`, `Deep.exact_stride_E`, `Deep.exact_stride_D` |
| No length-one through four defects. On any physical walk the length-five defects are exactly the occurrences of `01010`. An occurrence gives a bad start at every larger length. | [MotifCore.lean](MotifCore.lean), [MotifFive.lean](MotifFive.lean), `Motif.no_short_defects`, `Motif.five_exact`, `Motif.count_le` |
| Exact five-letter counts in both families, minimum long-family increment stride ten, and simultaneous unboundedness at all lengths from five onward. | [Motif.lean](Motif.lean), `Motif.short_growth`, `Motif.deep_growth`, `Motif.exact_stride_N5`, `Motif.all_lengths` |

## Trust boundary

The generic insertion and continuation arguments are parametric proofs. Many concrete closed checks of replay data use `native_decide`, recorded explicitly by `#print axioms`. They additionally trust Lean's compiled evaluation. The source contains no `sorry` or project-declared axioms. The reference period, the five-letter identity and the arithmetic stride arguments can be inspected independently of the numerical orbit certificates.

The 251,972,862 representative calculations, the classification of all remaining shapes, minimality exclusions, excursion-cycle spectrum, common-maximizer inequalities and probability laws are **outside this formalization**. Their evidence is the mathematical proof, finite native computations and independent replay described in [REPRODUCE.md](../REPRODUCE.md).
