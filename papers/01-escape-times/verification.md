# Paper I verification guide

[Paper overview](README.md) · [Cross-volume index](../COVERAGE.md) · [Evidence tiers](../VERIFICATION.md)

Paths below are relative to [research/advance](../../research/advance/) unless stated otherwise. T numbers with three digits identify rows in the cross-volume index. T3 denotes a finite computation or certificate and T4 denotes the mathematical argument connecting the checks to the result. The commands sample the evidence. They do not reproduce every search.

## Chapter 36

| Book rows | Paper labels | Evidence |
|---|---|---|
| T223 | `ee:residence`, square | T3 + T4. [Square clock](../../research/advance/clock/BOUND.md), `clock/verify.py` and `clock/blocked.txt` support the coefficient 18. The separate hand argument in appendices A01–A02 gives 5400. |
| T223, T225 | `ee:residence`, `ee:return` | T4. [Two-row argument](sections/02-rect.tex) uses whole horizontal pairs and restricts the sign word on an exit through the entry side. See `clock/rectangle/README.md`. |
| T223 | `ee:residence`, critical curve | T3 + T4. [Curve proof](sections/03-curve.tex), `clock/rectangle/critical.py` and `clock/rectangle/critical_audit.py`. |
| T226 | `ee:twelve` | T4. [Peak and valley budgets](sections/A02-sharp.tex) use positive weights with $W_{h+1}\le9W_h/5$. The bound exempts at most twelve peaks. |
| T227 | `ee:irrational` | T4. [Scalar-coordinate argument](sections/05-profile.tex) assumes corrections bounded uniformly on each bounded interval of levels. See `clock/rectangle/PROFILES.md`. |
| T224, T228 | `ee:optimal`, `ee:completion` | T4. [Fixed field and endpoint completion](sections/06-field.tex), `clock/rectangle/FIELD.md`. |
| T229, T230 | `ee:eventhm`, `ee:odd` | T3 + T4. [Spin interactions](sections/07-depend.tex) and appendices A03–A10. See `clock/rectangle/EVEN.md`, `LINES.md`, `PLAQUETTE.md` and `MIXED.md` in the same folder. |

The coefficient bound permits locally finite even interactions. The corresponding range claim in `ee:odd` assumes uniformly bounded diameters for those interactions. Read its two nonlinear odd families separately.

## Replay

From the repository root, the following checks the stronger square bound. Keep Python assertions enabled.

```sh
python -B research/advance/clock/verify.py
```

The verifier checks the finite range and the uniform tail from $n=15$, then prints `PASS`. See [the rectangle directory](../../research/advance/clock/rectangle/) for the separate critical-curve and clock calculations.
