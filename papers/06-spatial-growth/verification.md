# Paper VI verification guide

[Paper overview](README.md) · [Cross-volume index](../COVERAGE.md) · [Evidence tiers](../VERIFICATION.md)

Paths below are relative to [research/advance](../../research/advance/) unless stated otherwise. T numbers with three digits identify rows in the cross-volume index. T3 denotes a finite computation or certificate and T4 denotes the mathematical argument connecting the checks to the result. The commands sample the evidence. They do not reproduce every search.

## Proof and computation map

| Book rows | Evidence |
|---|---|
| T190–T192, Chapter 30 | T3 + T4. [Visit packing](sections/01a-area-pack.tex), [box growth and the square family](sections/01b-area-growth-square.tex), `area/PACKING.md`, `area/SQUARE.md`, `area/GROWTH.md` and `area/growth.py`. The growth inequality assumes finite support and $T\le E$. |
| T193–T201, Chapter 31 | T3 + T4. [Proof statements](sections/02a-front-main.tex) and [audit commands](sections/front-audit.tex). The working directory for the principal searches is [five-other/narrow/front](../../research/advance/five-other/narrow/front/). Large runs require substantial memory. |
| T219–T220, Chapter 35 | [Two-ended limit and crossing arguments](sections/03a-wakes-cross-narrow.tex). T4 for the trichotomy using Paper II's finite-prefix control. T3 + T4 for the corridor bounds, including `five-other/fresh.cpp` and `five-other/corridor.cpp`. |
| T221 | T3 + T4. [Old-wake proof and table](sections/03b-wakes-record.tex), `wakes/wake.cpp` and archived logs below. `five-other/ports.py` checks examples of end limits. |
| T222 | T3 + T4. [Fixed-block theorem](sections/03c-add35-firstexception.tex), `strips/eight/check_wakes.py`, `periods.cpp`, `frontier.cpp` and `sweep.cpp` in that directory. |

## Old-wake searches

[The earlier audit](../../research/review/AUDIT.md) reports re-execution of `all18`, `legal5-18` and `all19`. The three larger results use the preserved [all20](../../research/advance/wakes/all20.log), [d9-21](../../research/advance/wakes/d9-21.log) and [legal5-21](../../research/advance/wakes/legal5-21.log) logs. In particular, the 2,650,288,355,107-node count belongs to `d9-21`.

The [selected checks](README.md#selected-checks) test the growth calculation, end-limit examples and short-period constraints. None reruns those six exhaustions. See the [search documentation](../../research/advance/wakes/README.md) for the parameters. A cycle on an infinite end-limit background need not be the actual permanent tail of a finite seed.
