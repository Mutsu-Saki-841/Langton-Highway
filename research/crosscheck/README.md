# Independent replay and strip certificates

This single-threaded C# implementation uses the .NET 8 SDK or a newer SDK with the .NET 8 targeting pack and runtime. It has no package dependencies. It replays each active seed from time zero on a sparse set of integer coordinate pairs. It reads no trajectory tables or code from the other implementation. It shares the 104-bit target word and the mathematical strip argument.

## One-command check of the positive-defect families

Run in this directory.

```sh
dotnet run -c Release -- --special
```

The expected final line is `verified 31 direct seed replays and 14 infinite-family certificates`. The fourteen include two shorter alternative base placements. The only input files for this command are the four `strip-*-events.csv` and `strip-*-layers.csv` tables. The code reconstructs the tables, compares every field and checks all counters. It also replays the next placement under each induction step and two placements 5,000 shifts away. Induction through the matching cuts, rather than extrapolation of any numerical sample, establishes the infinite claims.

Write $v=(-2,-2)$, E for the first time of the permanent periodic suffix and D for the overlapping 10-bit defect count. All masks in this directory use hexadecimal. The four seeds in [frontier-220.csv](frontier-220.csv) have the following laws on translating their anchors by $nv$ for $n\ge 0$.

| Mask | Anchor | E | D |
| --- | --- | ---: | ---: |
| 1176 | (−144,−117) | $34095 + 220n$ | $12705 + 47n$ |
| 9602 | (−141,−124) | $25959 + 220n$ | $8437 + 47n$ |
| 1176 | (−42,−15) | $22875 + 220n$ | $10308 + 47n$ |
| 9602 | (−31,−14) | $13859 + 220n$ | $5852 + 47n$ |

All four have the same [60 paired crossings](strip-220-events.csv) at cuts 22 and 26. In the [four height layers](strip-220-layers.csv) the pre-onset visit counts are 66, 61, 44 and 49. The defect counts are 14, 16, 10 and 7. Both the onset and the eventual tail lie below the lower cut. Mask 1176 uses only three columns and four rows, with seven edge-connected black cells.

For mask 4238 take the anchor $(-146,-117)+(10k+j)v$ with $0\le j<10$ and $k\ge0$. Then $E=e_j+6912k$ and $D=d_j+1324k$.

| j | $e_j$ | $d_j$ | First certified shift index |
| ---: | ---: | ---: | ---: |
| 0 | 142388 | 61814 | 0 |
| 1 | 125481 | 52277 | 1 |
| 2 | 141339 | 61029 | 2 |
| 3 | 128776 | 53682 | 3 |
| 4 | 125320 | 51532 | 4 |
| 5 | 143616 | 61079 | 5 |
| 6 | 137776 | 58322 | 6 |
| 7 | 149312 | 64484 | 17 |
| 8 | 138972 | 58188 | 8 |
| 9 | 180588 | 81873 | 9 |

The ten [certified placements](frontier-4238.csv) share exactly the same [145 paired crossings](strip-4238-events.csv) at cuts 65 and 105 and the same [40 layer counts](strip-4238-layers.csv). For $j=7$, a finite replay covers shift 7. Shift 17 has $E=156224$ and $D=65808$, the prescribed first increment. The strip proof applies from 17 onward. For every certificate above, all crossing phases equal −1, so all the crossings occur before E.

The smallest positive step yielding an eventually constant increment is 10 for both sequences. Their respective mean slopes $3456/5$ and $662/5$ force any such step to be divisible by five. The differences $e_5-e_0=1228$ and $d_5-d_0=-735$ disagree with the corresponding five-step averages, and these discrepancies repeat every ten shifts.

To export each table again, run

```sh
dotnet run -c Release -- --samples frontier-220.csv --pump-csv check-220.csv --csv poses-220.csv --common-log check-220
dotnet run -c Release -- --samples frontier-4238.csv --periods 10 --pump-csv check-4238.csv --csv poses-4238.csv --common-log check-4238
dotnet run -c Release -- --samples families-4238.csv --csv check-residues.csv
```

The first two commands give the data in `rays-*.csv`, `starts-*.csv` and `strip-*.csv`, respectively. The last gives `residues-4238.csv` including shift 7.

## Reproduce

Run the following commands from this directory. The first exercises 16 small regression cases. The next two enumerate every contacted placement in a finite height range and certify the infinite extensions for the **selected** masks. The last command checks just one infinite family.

```sh
dotnet run -c Release -- --samples examples.csv --csv replay.csv
dotnet run -c Release -- --height 256 --csv tri.csv --pump-csv tri-rays.csv
dotnet run -c Release -- --mask 50B3 --mask 8001 --mask FFFF --height 256 --csv masks.csv --pump-csv mask-rays.csv
dotnet run -c Release -- --mask 50B3 --point -139 -123 --pump-csv one-ray.csv
```

All generated CSV files use UTF-8, no BOM and LF endings. The included examples cover seven individual vertical triomino placements where a four-block run after contact breaks down, a never-contacted seed, and a ray with a 312-step onset increment. The temporary-repeat flag refers to the exact anchor in each row. For example, the row (−99,−80) is ten shifts from (−79,−60). At the unshifted placement, the first four-block run after contact is permanent and begins at 68,096, with earliest periodic onset 68,094.

| File from commands above | Data rows | SHA-256 |
| --- | ---: | --- |
| replay.csv | 16 | `ff33dad444ee4eab38fdc3c7ee60c6142906c914fcd8a6b0babddda4da5586f5` |
| tri.csv | 18,485 | `375c51f0e88271e51875c6effe6f79f80b26952fc758a4b933687e2da3a7a65b` |
| tri-rays.csv | 152 | `a76389c0862d7bf898f83168e2108fc74f8516b382cc365de36c8ee79507795b` |
| masks.csv | 10,553 | `3fab8b083ecc4b9f8ecc5004781f384a1da6a28734d24e244ff8a40798939aad` |
| mask-rays.csv | 88 | `bddf0618d288f9c6afaa1ac32311a827b9ba98f9b3311fd9e558f19b136b4181` |

Only use a run with a successful exit code. Exceeding a time budget or failing to find matching cuts yields an inconclusive result, and the CSV can then be incomplete.

### Modes

* Coordinates increase east and north. At time zero the ant at the origin faces north. It turns right on white (0), left on black (1), flips the cell and advances. Time indices refer to the state just before the read. Heading 0, 1, 2, 3 means north, east, south, west.
* For `--mask HEX`, bit `4*y+x` denotes the black cell at `(qx+x,qy+y)` for 0 ≤ x,y ≤ 3. The anchor (qx,qy) is the lower left of the 4×4 mask, whether occupied or not. Repeat the option for additional masks. With no explicit mask, the six oriented edge-connected triominoes are Ih=0007, Iv=0111, Lne=0013, Lnw=0023, Lse=0031, Lsw=0032. The L suffix names the missing corner.
* `--from A --until B` enumerates first contacts in [A,B). Defaults are 0 and 10081. This mode covers a time range only.
* `--height H` enumerates all contacted placements with minimum seed height below H+4, where $h(x,y)=-x-y$. `--frontier H` restricts this to the band [H,H+4). Supply `--pump-csv FILE` to certify every band representative by the strip argument. Omitting this option skips the infinite translation argument.
* `--point X Y` tests one anchor for each selected mask. `--samples FILE` reads explicit lines of `mask,qx,qy` with mask in hexadecimal and integer coordinates in decimal. Comments start with # and extra columns are ignored. In these modes `--pump-csv FILE` requests a strip proof for every listed seed, so each must be contacted and have minimum height above 21.
* For explicit rays, `--periods p` requests cuts at distance $4p$ and translation by $pv$. With `--common-log NAME`, the ordered crossing records and layer counts must agree literally across all requested rays. Output files are `NAME-events.csv` and `NAME-layers.csv`.
* `--budget K` permits K steps from first contact, default 250000. `--csv FILE` writes individual results. The default output goes to the terminal. All checks use integer equality. Arithmetic overflow raises an exception.

## Exact terminal test

Let $W$ be the 104-bit word in Program.cs. Its only cyclic shift equal to itself is the identity. Follow the prescribed turns from the origin facing north. The ant returns to heading north with displacement $v=(-2,2)$. Let $X$ be the set of read sites in the block, and $M$ those read an odd number of times. Define

$$
U=\bigcup_{k\ge0}(X+kv),\qquad
A(z)=\bigoplus_{j\ge1} [z+jv\in M]\quad(z\in U).
$$

The set U is a union of 22 rays, and A has exactly 13 black sites. If $v=(2a,2b)$, the pair $(ax-by,x\bmod2)$ distinguishes lines modulo integer multiples of v. On each line retain sites where $ax$ is at least its minimum among X. This implements exact membership in U. Walking backwards from each point of M while still inside U constructs A.

The verifier first checks that A generates W. After one block the color at $z+v$ equals $A(z+v)\oplus[z+v\in M]=A(z)$ for every $z\in U$. Induction gives the infinite continuation. Conversely, two boards with this same future word and pose must agree on U. A discrepancy at a site would be observed on its first visit. Thus agreement with A on U in the ant's frame is both necessary and sufficient. Agreement outside U is irrelevant. A negative test adds a black cell 999 periods ahead in each orientation.

After detecting a full W, the code checks this criterion at the **end** of that block. The most recent block itself then belongs to the permanent tail. A rejected block followed immediately by W cannot be rescued by that next copy, since the first copy would then have been permanent as well. The blank run independently checks that this W matches the blank trace starting at time 9977.

* `hit` is the earliest read of a seed cell. A blank field in sample mode means complete avoidance.
* `phase` is the beginning of the first permanent whole W searched from contact. The pose and displacement fields use this phase. The onset can precede this phase.
* `onset` is the earliest start E of the 104-periodic suffix, one plus the largest $t$ with $b_t\ne b_{t+104}$, or zero if no mismatch occurs. After the certified block all comparisons agree. The tail displacement and orientation follow because the turns are determined by the read bits.
* `defects` counts each overlapping 10-bit window outside the 84 length-10 cyclic factors of W. All future windows are legal once a complete certified copy has been read.
* `false_four` is 1 if a post-contact run of four full W copies is followed by a discrepancy. The blank initial transient is excluded from this test for an active seed.

## Completeness of the seed search

Before the first read of any seed cell, the orbit is exactly the blank orbit. At each blank site p, enumerate $p-z$ for every mask offset z and retain the first occurrence of each anchor. A seed never contacted follows the blank trace forever. For an explicit anchor the code checks the finite transient and solves membership on every translated ray of the blank block.

The blank block has minimum h of 5 and gains 4 each cycle. For seed height span d and minimum below H+4, no first contact can occur in a block whose minimum is at least H+4+d. The code uses the largest span requested. The initial transient and first block never exceed h of 21. Thus for H greater than 21, moving a placement in the frontier band by $(-2,-2)$ postpones first contact by exactly 104, and preserves avoidance. Reversing this translation as needed reduces all higher placements to the frontier band.

## Repeating a strip

Pump.cs replays every crossing of $h=c$ and $h=c+4p$, using the convention that a cut separates $h<c$ from $h\ge c$. If the periodic tail continues crossing the intervening strip after E, the replay extends through these crossings. A full block beyond the cuts and a compatible height drift certify that no crossing was omitted.

For $1\le c$ and $c+4p\le\min h(\text{seed})$, the ant starts below both cuts and every seed cell is on the upper side of both. The intervening strip is initially white. The ordered crossing records must match after translating the lower one by $p(-2,-2)$. Each record contains the destination, heading, literal suffix of up to nine previous read colors, and the periodic phase at arrival, with a distinct pre-onset marker. The states at E−1 and E must both lie on the same side outside the strip. The terminal tail may finish on the other side.

Splice the portion below the upper cut to a translated copy of the portion above the lower cut. The two portions have disjoint cells. Crossings alternate directions, and the matching records join the corresponding local excursions in order. Each excursion reads exactly the cells of its own side, which have been updated by exactly the preceding excursions on that side. This verifies the spliced orbit from the translated seed. The new strip has an unchanged crossing record on each boundary, so the same operation iterates.

There is one transition from pre-onset to periodic phase. Its mismatch against the next cycle survives because E−1 and E stay together outside the copied strip. Each insertion increases E by the number of reads in the strip before E. The suffix annotations preserve even the 10-bit windows that straddle a crossing, so each insertion adds the number of bad windows **ending** in the strip. The code also independently simulates the first translated placement to test these predictions.

## Checks at H = 256

For the triomino runs, 188 of 18,485 placements contained a temporary four-block run. The largest E in the finite part was 93,136 and the largest defect count was 50,522, both at mask 0031 with anchor (11,−11). The 152 frontier families have onset increments 104 in 148 cases and 208 in four cases. Every defect increment is zero, so the same maximum defect count holds for all translations of these six masks. In contrast, E has no global finite maximum.

For 50B3, 8001 and FFFF there were 10,553 placements in the finite part, including 317 temporary four-block runs. Among 88 frontier families, 82 have increment 104, five have increment 208, and one has increment 312. For example the ray of mask 50B3 at $(-139,-123)+n(-2,-2)$ has $E=65148+312n$ and 23,399 defects for every integer $n\ge0$. These runs are cross-checks on selected masks only.
