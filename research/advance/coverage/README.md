# Independent coverage audit for the joint menu

The reduced menu preserves the maxima of all the intermediate rows under upper bounds on $N_5$ and the anchor radius. This check covers every window length and onset. It also verifies that every retained row occurs in the source data. The check starts from the intermediate files. Their generation from ant trajectories, the geometric enumeration of placements and the 27 separate growing-cost branches are upstream results.

## Results

| Intermediate type | Checked rows | Retained rows | Witness has smaller cost | Witness has smaller radius |
|---|---:|---:|---:|---:|
| Short windows S | 3,544,157 | 45,212 | 3,046,745 | 2,350,930 |
| Long windows and onset C | 2,452,432 | 54,068 | 1,950,871 | 191,720 |

The two strict comparisons may overlap. All 99,280 retained rows have exactly one source occurrence in the 17 units. The 16 additional inactive rows are also covered. None is needed as a source for a retained row. The unpacked S/C stream has 13,698,954 bytes. It coincides byte for byte with the S/C subsequence of reduced.csv.

For the long rows the selected comparisons use 109,112,212 static tests including the two endpoints, 160,252 moving-breakpoint tests and 4,904,864 checks of the onset. These counts exclude the inactive row and the second direct arithmetic pass. The moving correction is positive in 6,485 comparisons. Its values on odd and even radii differ in 1,237. [A worked example](PARITY.md) gives a case where this distinction changes the actual joint optimum.

## Reproduction

Run from the langton-three root. The checker uses C++17 and Python 3.10 or newer with standard libraries. The directory tmp/advance-joint must contain 0.csv through 15.csv, rays.csv and reduced.csv, as emitted by the full run and reduction of [joint.cpp](../joint/joint.cpp). Supply a different folder with --raw if necessary.

~~~sh
mkdir -p tmp/advance-coverage
c++ -O3 -std=c++17 advance/coverage/verify.cpp -o tmp/advance-coverage/verify
python -B advance/coverage/audit.py --checker tmp/advance-coverage/verify
~~~

Without the intermediate files the following tests remain available.

~~~sh
python -B advance/coverage/audit.py --packed-only
python -B advance/coverage/slice200.py --replay
~~~

The first verifies the archive fingerprint, the reconstructed blank trajectory and all 16 inactive witnesses. The second derives the budget-200 example from the two joint tables and directly checks 318 placements. Only the full command tests coverage of the 17 units.

[metrics.csv](metrics.csv) gives the results per unit and by number of moving terms. [report.json](report.json) records input hashes and the SHA-256 of the full witness map. Normal verification compares these files. The optional switch --record regenerates them. To preserve the temporary witness stream add --save-map followed by a new file path. It consists of 5,996,605 little-endian unsigned 32-bit integers, each the zero-based line number of a witness in the decompressed menu. Read the source S/C lines in file order 0 through 15, then rays, then the inactive S rows from lengths 5 through 19 and the inactive C row. The map has SHA-256

~~~text
0406d0a5e9242b1beca9e4a7bc7c5f516dc2ddf47b9a620ee9108f7f59fc58f7
~~~

## Why the test covers unbounded radii and lengths

Write $f=N_5$ and $\rho=\max(|x|,|y|)$ for the initial anchor. A replacement must have no greater $f$ or $\rho$. For an S row it must have the same length and no smaller score. The length-five feasible set also decides feasibility at lengths one through four, whose scores all vanish.

For a C row, let $p$ be the number of growing matches, $e_i$ their stored lengths plus one and $(L_j,c_j)$ the fixed length and multiplicity pairs. At an allowed radius $R\ge\rho$ the row is evaluated at its farthest eligible index $n=\lfloor(R-\rho)/2\rfloor$ if $p>0$. The score is nondecreasing in $n$. Write $t_+=\max(0,t)$ and

$$
 F(r)=a+pr-\sum_j c_j(L_j+1-r)_+,\qquad
 N_r=F(r)-\sum_{i=1}^p(r-e_i-104n)_+,\quad r\ge20.
$$

For $p=0$ the sum vanishes. The audit seeks a retained row $u$ replacing a source row $z$ with the same $p$. A single successful comparison works simultaneously for the entire admissible domain of $z$.

1. For the two parities $\epsilon=0,1$ write $R=2q+\epsilon$ and $s=r-104q$. The penalty becomes $G_\epsilon(s)=\sum_i(s-e_i-104\lfloor(\epsilon-\rho)/2\rfloor)_+$. Compute $D=\max_{\epsilon,s}(G_{u,\epsilon}(s)-G_{z,\epsilon}(s))$ over the whole real line. The difference is zero on the left, constant on the right since the counts $p$ agree, and affine between the two sets of breakpoints. It suffices to test zero as a possible value and evaluate both penalties at the union of their breakpoints.
2. Compute the minimum of $F_u-F_z$ on $r\ge20$. The common term $pr$ cancels. Check 20, every fixed breakpoint from either row and the constant limiting difference $a_u-a_z$. [verify.cpp](verify.cpp) integrates differences of slopes from right to left. A minimum at least $D$ proves the claimed domination. The criterion is sufficient even though $r$ and $s$ need not vary independently.
3. Check each accepted pair again using direct sums for the fixed part. For the moving part evaluate all breakpoints at $R=210,211$, where every row is feasible because the maximum base radius is 209. Changing $R$ by two translates every moving breakpoint by 104. The maximum difference over the real line is therefore the same throughout each parity class.
4. The limit as $r$ grows at fixed $R$ is $E=a+\sum_i e_i+104pn$. Compare these limits directly at $R=\rho_z,\rho_z+1$. Each then increases by $104p$ per two units of radius. For unlimited radius at finite $r$, every row can reach its static value. For unlimited radius and onset, any row with $p>0$ is replaced by one with the same unbounded behavior.

Candidates are indexed by cost, radius and five necessary static comparisons. The search order does not enter the proof. A missing witness aborts the check. Python independently reads every map entry and verifies the two constraints, S values, lengths, $p$ and exact source provenance. Neither auditor imports the production query or reduction code. This verifies preservation of the maximum and a feasible witness. It imposes no requirement to preserve all tied placements or to minimize the size of the menu.

## The inactive representative

[audit.py](audit.py) traces the blank board through time $9977+104$. The translated earlier board agrees with the later one on the future rays of that last 104-step tile. The heading is restored, the drift is $(-2,-2)$ and the preceding letter disagrees with the periodic extension. Thus $E=9977$. The entire square $[-7,10]^2$ of 324 cells has been visited by time 8234. It contains every normalized patch of radius at most seven. The singleton at $(-8,-7)$ is absent both from the finite path and from all future rays. This verifies the smallest inactive radius eight.

For this seed count the short windows directly. At longer lengths, for each start before entry find its longest standard match of length at least 20 when one exists. The 104 distinct standard 20-blocks determine its phase uniquely. If $h_t$ starts have exact match length $t$, then $h_t-h_{t+1}$ counts maximal matching runs of length $t$. This recovers the inactive C row without an input table.

