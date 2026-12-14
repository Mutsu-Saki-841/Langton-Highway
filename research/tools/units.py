"""Compact raw unit inputs for the independent checker, Python 3.10+.

--restore TMP rebuilds the 29 expected input folders from two archive files.
--compare RAW checks the unit tables of an independent fresh census.
--capture RAW is a maintainer operation. It writes data/units.json.gz.
"""
from contextlib import ExitStack
import argparse
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data'
PACK = DATA/'units.json.gz'
GROUPS = ('4x4','1x12','12x1','2x6','6x2','3x5','5x3')
RAYS = {g:('full' if g=='4x4' else 'slim/'+g+'-rays') for g in GROUPS}
UNITS = tuple(RAYS.values()) + tuple(f'direct/chunk{j:02d}' for j in range(16)) + tuple(
    'slim/'+g+'-direct' for g in GROUPS[1:])


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def merged(directory, prefix):
    header = None
    rows = {}
    for path in sorted(directory.glob(prefix+'-*.csv')):
        with path.open(encoding='ascii') as f:
            head = f.readline().strip()
            if header is None:
                header = head
            check(head==header and header.startswith('mask,'),path)
            for line in f:
                mask = int(line.partition(',')[0])
                check(1<=mask<65536 and mask not in rows,path)
                rows[mask] = line.rstrip('\r\n')
    check(rows, (directory,prefix))
    return '\n'.join([header]+[rows[m] for m in sorted(rows)])+'\n'


def unit(directory):
    summary = (directory/'summary.txt').read_text(encoding='ascii')
    check(summary.splitlines()[0].endswith(' missing=0'),'incomplete unit '+str(directory))
    return {'stats-0.csv':merged(directory,'stats'),'factors-0.csv':merged(directory,'factors'),
            'summary.txt':summary,'radii.csv':(directory/'radii.csv').read_text(encoding='ascii')}


def read():
    with gzip.open(PACK,'rt',encoding='ascii') as f:
        u = json.load(f)
    check(set(u)==set(UNITS) and len(u)==29,'unit coverage')
    for k in UNITS:
        check(set(u[k])=={'summary.txt','radii.csv','stats-0.csv','factors-0.csv'},k)
        check(u[k]['summary.txt'].splitlines()[0].endswith(' missing=0'),k)
    return u


def capture(raw):
    u = {k:unit(raw/k) for k in UNITS}
    with gzip.GzipFile(filename=str(PACK),mode='wb',compresslevel=6,mtime=0) as f:
        f.write((json.dumps(u,sort_keys=True,separators=(',',':'))+'\n').encode('ascii'))
    check(read()==u,'round trip')
    print('PASS. Captured 29 unit summaries, shape statistics, radii and window tables.')


def compare(raw):
    u = read()
    for k in UNITS:
        check(u[k]==unit(raw/k),'unit differs '+k)
    print('PASS. All 29 unit tables match after merging worker shards by mask.')


def restore(raw):
    check(not raw.exists(),'a new output directory is required')
    units = read()
    for k in UNITS:
        d = raw/k
        d.mkdir(parents=True,exist_ok=False)
        for name,chunk in units[k].items():
            (d/name).write_bytes(chunk.encode('ascii'))
    counts = dict.fromkeys(GROUPS,0)
    with gzip.open(DATA/'branches.csv.gz','rt',encoding='ascii') as f, ExitStack() as opened:
        title = f.readline().rstrip('\r\n').split(',',1)
        check(title==['group','mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k'],'branch header')
        streams = {}
        for g,k in RAYS.items():
            streams[g] = opened.enter_context((raw/k/'rays-0.csv').open(
                'w',newline='\n',encoding='ascii'))
            streams[g].write(title[1]+'\n')
        for line in f:
            g,_,payload = line.partition(',')
            check(g in streams and payload.endswith('\n'),'branch group or terminator')
            streams[g].write(payload)
            counts[g] += 1
    check(list(counts.values())==[1832969,85808,85808,91424,91424,2542,2542],'row totals')
    compare(raw)
    print(f'PASS. Restored {sum(counts.values()):,} branch rows under {raw}.')
    print('This restores inputs only. Run the independent verifier to replay the ant.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    a = p.add_mutually_exclusive_group(required=True)
    a.add_argument('--restore',type=Path,metavar='TMP')
    a.add_argument('--compare',type=Path,metavar='RAW')
    a.add_argument('--capture',type=Path,metavar='RAW')
    args = p.parse_args()
    if args.restore:
        restore(args.restore)
    elif args.compare:
        compare(args.compare)
    else:
        capture(args.capture)
