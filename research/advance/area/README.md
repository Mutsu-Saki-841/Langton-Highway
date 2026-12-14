# Area, growth and exact window comparison

The square-grid ant turns right on white, left on black, flips the
site and steps forward. It starts at the origin facing north.
A bad length-$r$ start reads a word absent from the cyclic 104-letter
standard period. $N_r$ counts such starts with overlaps, and $E$ is
the first time of a permanent standard tail. Each note specifies the
domain of its counts.

|Result|Scope|Proof|
|---|---|---|
|At most $(13/3)\lvert Q^{+7}\rvert+130935(N_{21}+1)$ reads in a finite set $Q$|Arbitrary colorings, any time interval|[PACKING](PACKING.md)|
|Every fixed $\lambda>0$ admits $N_8=0$ and $N_{\lfloor\lambda L\rfloor}=E=(52/3)L^2+O_\lambda(L)$ in a square of radius $L$|Finite seeds, $m+N_{21}=O_\lambda(L)$, all pre-entry reads inside the square|[SQUARE](SQUARE.md)|
|For $T\le E$, $15(d_T-d_0)\le7N_{21}(T)+148$, where $d_T$ is the sum of the spans of seed and track|Finite seeds, including unresolved trajectories|[GROWTH](GROWTH.md)|
|The least multiplier in $N_r\le cN_k$ for every $1\le k\le r$|Whole trajectories, finite or arbitrary initial support|[RATIO](ratio/README.md), [short cases](ratio/SHORT.md)|

The first two estimates show sharpness of the local area coefficient.
They do not bound all visits outside the square under an eight-letter
budget. The exact whole-trajectory multipliers involve a separate
problem. They have a fifteen-row formula for $k\ge14$, and an explicit
list of the pairs for which only a supremum is possible.

## Reproduction

Run in this directory with Python 3.10 or newer, standard library only.

~~~sh
python -B check.py
python -B growth.py
python -B ratio/verify.py
python -B ratio/short.py
python -B ratio/folds.py
python -B ratio/three.py
~~~

The first two scripts check the local finite data for the area and
growth arguments. The last four verify the window comparisons. The
finite-seed upper bounds for short windows use the project's
[nine-letter theorem](../compact-nine/README.md). Other cross-references
give context and alternate proofs.

To construct a sweep or request a finite extremizer use

~~~sh
python -B construct.py 2 --replay --sites
python -B ratio/ratio.py 10 12 --sites
python -B ratio/ratio.py 21 105
~~~

## Files for distribution

Use the files listed here and omit the scratch directory `work/`.

~~~text
README.md  PACKING.md  SQUARE.md  construct.py  check.py  check.txt
GROWTH.md  growth.py   growth.txt

ratio/
  README.md    ratio.py     verify.py      verify.txt
  forbidden.txt             witnesses.txt
  SHORT.md     short.py     short.txt
  FOLDS.md     folds.py     folds.txt
  THREE.md     three.py     three.txt
  finite10-bad.txt          finite10-folds.txt
  finite11-bad.txt          finite11-folds.txt
~~~
