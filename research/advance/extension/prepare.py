"""Extract the already-audited components without editing either source."""
from pathlib import Path
import gzip, sys
here = Path(__file__).resolve().parent
dest = Path(sys.argv[1]) if len(sys.argv)>1 else here/'scratch'
dest.mkdir(parents=True,exist_ok=True)
def excerpt(name, first, end):
    txt = (here.parent / name).read_text(encoding='utf-8')
    assert txt.count(first)==1 and txt.count(end)==1
    return txt[txt.index(first):txt.index(end)]
src = excerpt('global/surface.cpp','constexpr int L=20,','struct Key {')
src += excerpt('joint/joint.cpp','constexpr int K=20,','struct PrefixTable {')
src += excerpt('joint/joint.cpp','struct Short {','struct Summary {')
(dest/'reused.inc').write_text(src.replace('check(','require('),encoding='utf-8')
merge = excerpt('joint/joint.cpp','struct Summary {','struct Job {')
merge += excerpt('joint/joint.cpp','template<class Func>void parse(','struct Inputs {')
(dest/'merge.inc').write_text(merge.replace('check(','require('),encoding='utf-8')
groups = ('1x12','12x1','2x6','6x2','3x5','5x3')
files={g: (dest/f'{g}.rays').open('wb') for g in groups}
with gzip.open(here.parent.parent/'data/branches.csv.gz','rb') as r:
    header = next(r)
    for out in files.values(): out.write(header.split(b',',1)[1])
    for line in r:
        if line.startswith(b'4x4,'):continue
        group, row = line.split(b',',1)
        files[group.decode()].write(row)
for out in files.values():out.close()
print('Prepared',len(groups),'groups in',dest)
