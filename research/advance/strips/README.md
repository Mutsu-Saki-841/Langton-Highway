# Strip and endpoint results for the square domain

The statements use the tight-box anchor and square census of the main project. Every theorem is accompanied by a finite arithmetic or trajectory checker. The proofs distinguish the input coverage from the new calculations.

| Note | Main result | Checker |
|---|---|---|
| [STRIPS.md](STRIPS.md) | Fixed gaps for arbitrary finite span, exact short and long counts, and the common positive-branch maximizer from cost 225 | [check_strips.py](check_strips.py) |
| [WINDING.md](WINDING.md) | Unit winding from crossing times, the ordered-tree representation, optimal spans and the standard-cycle census | [check_winding.py](check_winding.py) |
| [STANDARD.md](STANDARD.md) | A common formula from index zero for every ordinary and exceptional square branch, including plateau indices | [check_standard.py](check_standard.py), [check_ordinary.cpp](check_ordinary.cpp) |
| [SIX.md](SIX.md) | The large-window budget crossing with the unique six-cycle ray, including ties | [check_six.py](check_six.py) |
| [JOINT.md](JOINT.md) | Uniform three-parameter bounds, full scaling diagram, finite endpoint reduction and a family returning to the lead | [check_joint.py](check_joint.py) |
| [CORNERS.md](CORNERS.md) | All minimal pairs of simultaneous budget and radius thresholds for the endpoint rule | [check_corners.py](check_corners.py) |
| [SWITCHES.md](SWITCHES.md) | At most five strict winning intervals for long windows, with the full list of radius classes | [check_switches.py](check_switches.py) |
| [EIGHT.md](eight/EIGHT.md) | Restrictions on the first exceptional eight-legal period in an eventually standard family of fixed powers and bounded gaps | [check_wakes.py](eight/check_wakes.py), [sweep.cpp](eight/sweep.cpp) |

## Reproduction order

Use Python 3.10 or newer, standard library only. From this folder the following runs perform the small checks and the synchronized table aggregations.

~~~sh
python -B check_strips.py
python -B check_winding.py --census ../../data
python -B check_standard.py
python -B check_six.py --census ../../data
python -B check_joint.py --tables --at 630000 1000000 10926771
python -B check_corners.py
python -B check_switches.py
~~~

The joint query takes $B,R,r$ in that order. It returns the value and maximizing endpoints in the ranges certified by the notes. For the ordinary plateau it identifies the additional indices. For five-letter values at most 8630 the output may omit finite and ordinary co-winners, as explained in [CORNERS.md](CORNERS.md). The separate eight-window investigation has its own reproduction commands in [EIGHT.md](eight/EIGHT.md).

The all-ordinary native check additionally needs a 64-bit C++17 compiler, the existing audit source and the archived branch data.

~~~sh
python -B check_standard.py --prepare
c++ -O3 -std=c++17 -pthread check_ordinary.cpp -o scratch/check_ordinary
scratch/check_ordinary scratch/branches.csv
~~~

The scratch directory and executable are temporary. Keep the plain-text output for comparison with [ordinary-run.txt](ordinary-run.txt). The two small-table dependencies from the [budget reduction](../budget/README.md) are its representatives and aligned branch counts. No script performs external network requests. The original census and budget replays remain the source of the coverage and finite exclusion data. These tests do not replace them.
