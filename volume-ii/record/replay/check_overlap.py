"""Check that lowering the cap with fixed indices preserves *each* histogram."""
import argparse
import hashlib
import tempfile
import subprocess
import os
from pathlib import Path
from finish import HEADS, HERE, PARTS, TASKS, OLD, check_heads, require, name, read_file


def verify(exe):
    check_heads()
    print('cap shard tasks nodes C7 depth sha256(rows)')
    for c, i in [(18, 0), (21, 841), (27, 320), (27, 0)]:
        p = HERE / 'full29' / name(i)
        flags = (subprocess.CREATE_NO_WINDOW | subprocess.IDLE_PRIORITY_CLASS) if os.name == 'nt' else 0
        with tempfile.TemporaryDirectory() as d:
            q = Path(d) / name(i)
            result = subprocess.run([str(exe.resolve()), str(HEADS), str(c), str(i), str(PARTS)],
                                    check=True, stdout=subprocess.PIPE, creationflags=flags)
            q.write_bytes(result.stdout)
            n, a = read_file(q, c, i, PARTS)
        m, b = read_file(p, OLD, i, PARTS)
        require(m == n == TASKS and a == b[:c + 1], (c, i, 'projection'))
        raw = ''.join(' '.join(map(str, row)) + '\n' for row in a).encode('ascii')
        print(c, i, n, sum(t[1] for t in a), sum(t[3] for t in a), max(t[2] for t in a),
              hashlib.sha256(raw).hexdigest(), flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('exe', type=Path)
    verify(ap.parse_args().exe)
