"""Rebuild the three rational series from the archived tables, without writing to the source tree."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import series as s


def main():
    if not __debug__:
        raise RuntimeError('Run Python without -O')
    folder = Path(__file__).resolve().parent / 'tables'
    baseline = json.loads(s.DATA.read_text(encoding='ascii'))
    original = s.DATA
    try:
        with TemporaryDirectory() as root:
            s.DATA = Path(root) / "counts.json"
            s.build(folder)
            actual = json.loads(s.DATA.read_text(encoding='ascii'))
            assert actual == baseline
    finally:
        s.DATA = original
    for k in (10, 12):
        with (folder / f'd{k}.csv').open(encoding='utf-8-sig', newline='') as f:
            rows = csv.reader(f)
            assert next(rows) == ['length','count']
            vals = [tuple(map(int,r)) for r in rows]
        assert [n for n,_ in vals] == list(range(k,5201))
        seq = s.expand(actual[str(k)]['physical'], s.D, 5200)
        assert all(seq[n]==c for n,c in vals)
        print('physical checks through 5200', k, len(vals), seq[5200])
    s.verify(actual, full=True)


if __name__ == '__main__':
    main()
