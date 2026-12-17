"""Apply deliberately bad in-memory variants to complete single-shard receipts.

Uses the five 0000.txt controls and their source data, without modifying any
file. These regressions check the reader, not the mathematical theorem.
"""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import run as audit


def test(a):
    checked = rejected = 0
    for f, family in enumerate(audit.FAMILIES):
        j = 0
        model = audit.fingerprint(f)
        clean, data = audit.one(f, j, a, model, None)
        body = data.split(b'\n', 2)[2]
        lines = body.decode('ascii').splitlines()
        inp = [defaultdict(list) for _ in audit.cc.PARENTS]
        src = audit.cc.read_shard(a.source, f, j, inp)

        def decode(records):
            blob = ('\n'.join(records)+'\n').encode('ascii')
            return audit.receipt(f, j, a, model, src, blob)

        def change(i, field, value):
            out = lines.copy()
            words = out[i].split()
            if isinstance(field, str):
                field = words.index(field) + 1
            words[field] = str(value)
            out[i] = ' '.join(words)
            return out

        def bad(description, records):
            nonlocal rejected
            if records == lines:
                raise RuntimeError((family, 'no mutation', description))
            try:
                decode(records)
            except ValueError:
                rejected += 1
            else:
                raise RuntimeError((family, 'accepted mutation', description))

        if decode(lines) != clean:
            raise RuntimeError((family, 'positive control failed'))
        checked += 1
        bad('foreign shard', change(0, 2, 1))
        bad('negative points', change(0, 'points', -1))
        bad('impossible work', change(0, 'steps', 1))
        bad('spurious aggregate field', [lines[0]+' parts 100', *lines[1:]])
        bad('duplicate counter', [lines[0]+' roots 7', *lines[1:]])
        bad('missing counter', [lines[0].rsplit(' ', 2)[0], *lines[1:]])
        bad('second aggregate', [*lines[:-2], 'A 5 0 1 1 1 0 22', *lines[-2:]])
        bad('no aggregate', [*lines[:-2], lines[-1]])
        bad('incorrect parent clock', change(-1, 2, 0))
        bad('missing completion', lines[:-1])
        bad('clock on a missing contact', change(-1, 4, 1))
        if clean['deferred']:
            bad('handoff payload', change(1, 5, 9999999))
            bad('truncated handoffs', [lines[0], *lines[2:]])
            bad('invalid last contact', change(-1, 5, 100000000))
        else:
            bad('unjustified contact', change(-1, 5, 5))
        if f == 0:
            bad('unaligned blocks', change(0, 'longest', 63))
            bad('empty scalar sample', change(0, 'sampled', 0))
        elif f < 3:
            bad('missing suffix', change(0, 'suffix', 0))
            bad('no trial', change(0, 'trials', 0))
            bad('extension', change(0, 'extensions', 103))
        else:
            bad('inconsistent split', change(0, 'split1', clean['split1']+1))
            bad('hash width', change(0, 'hash', 2**64))
            bad('too many stopped', change(0, 'stopped', clean['deferred']+1))
    print('Direct receipt controls:', checked, 'passed,', rejected, 'mutations rejected.')
    # This exact example really closes at T, but a B row with volume zero
    # must not be accepted by falling through the point-only branch.
    import case as worked
    try:
        worked.verify(0, 228279, 183, 0)
    except ArithmeticError:
        print('Worked example: a zero-volume band was rejected.')
    else:
        raise RuntimeError('accepted a zero-volume band as a point')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, default=audit.ALL)
    p.add_argument('--folder', type=Path, default=audit.HERE/'direct')
    p.set_defaults(exe=None, partial=False, smoke=0)
    test(p.parse_args())
