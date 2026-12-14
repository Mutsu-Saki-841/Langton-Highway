"""Read only constants, tables, and the packed automaton under comparison."""
from pathlib import Path
import sys
if not __debug__:
    raise RuntimeError('Please run with assertions enabled (no -O).')
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from ratio import W
from short import A, B, C, D, M
from folds import T22

def inputs():
    """Read the four text files independently of the production verifier."""
    bans = []
    rules = []
    for k in (10, 11):
        main = BASE / f'finite{k}-folds.txt'
        bans.extend((BASE / f'finite{k}-bad.txt').read_text(encoding='ascii').split())
        for line in main.read_text(encoding='ascii').splitlines():
            r = line.split()
            if k == 11:
                x, p, q, z = r
                r = ['2', x, p, D, q, z]
            n, x, p, mid, q, z = r
            rules.append((int(n), x, int(p), mid, int(q), z))
    assert len(bans) == len(set(bans)) == 176
    assert len(rules) == 74
    return (bans, rules)
