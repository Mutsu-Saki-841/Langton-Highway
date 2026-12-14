# Counting complete defect profiles

The manuscript is [profiles.tex](../paper/profiles.tex). An observation is the infinite binary sequence read by the ant. We identify two observations for counting here when all the numbers of bad starts agree, for every length. All constructions start on the square lattice at (0,0) facing north after a rotation. Files of seeds have two signed decimal integers x and y on each line.

## Reproduction

From this directory use Python 3.10 or newer with ordinary assertions enabled. Keep the neighbouring folders in the archive. No third-party Python packages are required. A C++17 compiler is needed for the separate phase check.

```text
python -B ports.py
python -B price.py
python -B terminal.py 47 48 1000000000000
python -B tiles.py
python -B samples.py
python -B middle.py
python -B dimension.py
c++ -O3 -std=c++17 cross.cpp -o cross
./cross
```

See [checks.txt](checks.txt) for the run with no additional arguments. On Windows use the built executable in the current directory. The program [ports.py](ports.py) tests all candidate phases, reads the 44 explicit words in [links.txt](links.txt) and excludes the remaining continuations by finite trees. [cross.cpp](cross.cpp) uses Cartesian coordinates and independently tests each pair, including different pairs giving the same residue. The 1,219 pairs are summed over five separate tests. Repetition of an arbitrary sequence of links follows from the separation proof in the manuscript.

The file [price.py](price.py) checks the unique least-cost long departure and the 93-bit guard. Its function `top(e,d,k)` counts the stratum with exactly d long intervals at the exact budget d(k−8), k≥14. Lower strata may also exist. For the 9-legal terminal result also run [entry.py](../entry/entry.py) in its own directory. It verifies physical realization of the paths. [terminal.py](terminal.py) independently checks the graph and calculates the sets of histograms. Entry j of a returned tuple is the number of starts of longest match j+12. The argument of `solve(e)` may be arbitrarily large.

The 10–13 analysis uses the component computations in [ten.py](../language/ten.py) and [memory.py](../local/memory.py). The script [middle.py](middle.py) checks the axial lower bounds, and [dimension.py](dimension.py) verifies the dimension bound with exact elimination. The upper estimate at k=9 and positive budget allows nonphysical paths. The exact degree there is open.

## Examples

```text
python -B realize.py 8 12501 12512 12555 --entry 80000 --save intervals.txt
python -B tiles.py 1 2 0 3 --save first.txt
python -B tiles.py 1 3 0 2 --save second.txt
```

The first command realizes three prescribed interior matches on 118 black cells. The other two give different 53-cell seeds with the same entry 673 and the same entire profile. The words include a certified infinite standard tail. [realize.py](realize.py) compares the change over one whole period on every future footprint, using finite support. Large inputs of the generator require memory proportional to the constructed word. The asymptotic proof uses only the finite link and graph tests.

The separate program [twins.py](../link/twins.py) additionally preserves the exact radius while moving one of two fixed patches through every allowed separation. Its proof uses a different construction.

