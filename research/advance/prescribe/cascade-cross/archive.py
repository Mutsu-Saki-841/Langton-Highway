"""Deterministic packing and projection checks for the two-wave bank."""
from hashlib import sha256
from pathlib import Path
import gzip
from cascade_api import need, rates, score
import cascade_query as query

HERE=Path(__file__).resolve().parent
FULL=HERE/'full'
ROOTS=FULL/'joined.double.dat.gz'
ORIGINAL=FULL/'original.ids.gz'
TODO=HERE/'todo.txt'
N=116104
SPECIAL=((68,133639),(68,146099),(68,154999),(68,158559),(68,165679),(120,110723),
         (183,158757),(183,164097),(183,167657),(183,169437),(183,174777),(183,176557))
ROOT_SHA='eada3589e5ffff2d4bb5bdacf9d1f0b2c1513e35cf3f60df1c498976d3b7d6b2'
OLD_SHA='65f6916ba871a3085ad059dd6064009745a5ad259c072ecfa4ac12c45bb35398'
OUTPUT_SHA='c969bc98328947682b54c7d1745bb31ddaf1fc04ced680c2bd8c244b529ff65d'
TODO_SHA='39ffaa6925c1c437aafb535cc385bd262b549219953fa96c6439a3b3579123e7'


def digest(raw):
    return sha256(raw).hexdigest()


def lines(data):
    return b'\n'.join(data)+b'\n'


def ascii_rows(seq):
    return ''.join(' '.join(map(str,s))+'\n' for s in seq).encode('ascii')


def integers(raw):
    return (tuple(map(int,s.split())) for s in raw.splitlines())


def read(path):
    path=Path(path)
    raw=path.read_bytes()
    if path.suffix=='.gz':
        raw=gzip.decompress(raw)
    return lines(raw.splitlines())


def same(path,raw,write):
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(gzip.compress(raw,compresslevel=7,mtime=0) if path.suffix=='.gz' else raw)
    need(read(path)==raw,('archive mismatch',path))
    print(path.name,'uncompressed SHA256',digest(raw),flush=True)


def old_rows(all_rows,original=None,write=False):
    need(digest(all_rows)==ROOT_SHA,'joined root digest')
    roots=all_rows.splitlines()
    lookup={x:i for i,x in enumerate(roots)}
    need(len(roots)==len(lookup)==N,'joined size')
    if original is not None:
        ids=[lookup[v] for v in original.splitlines()]
    else:
        ids=list(map(int,read(ORIGINAL).splitlines()))
    need(len(ids)==len(set(ids))==104761,'old size')
    need(all(0<=i<N for i in ids),'id range')
    need(digest(lines(roots[i] for i in ids))==OLD_SHA,'old bank order')
    print('original 104761 rows reproduced byte for byte, added',len(roots)-len(ids))
    same(ROOTS,all_rows,write)
    same(ORIGINAL,ascii_rows((i,) for i in ids),write)
    return ids


def package(full,profiles,chosen,small,old_prices=None,original=None,write=False):
    need(len(chosen)==5701 and chosen==sorted(set(chosen)) and 0<=chosen[0]<=chosen[-1]<N,
         'selected indices')
    need(digest(profiles)==OUTPUT_SHA,'joined output digest')
    need(rates()==query.RATES,'query rates')
    expect=iter(integers(small))
    compact=[]
    sel=set(chosen)
    prior=integers(old_prices) if old_prices is not None else None
    n=0
    for i,(row,out) in enumerate(zip(integers(full),integers(profiles),strict=True)):
        p=score(i,row,out)
        if prior is not None:
            v=next(prior)
            need((p.N(46),p.N(66),p.phase)==v[:3] and p.lengths==v[7:],
                 ('old score mismatch',i))
        if i in sel:
            need(next(expect)==(len(compact),*out[1:]),('sample replay mismatch',i))
            record=(i,*row,p.phase,*p.prices,len(p.lengths),*p.lengths)
            a=query.decode(record)
            need(a.source==i and a.row==row and a.phase==p.phase and
                 a.fixed==p.lengths and a.prices==p.prices,'compact decoding')
            compact.append(record)
        n+=1
    need(n==N and len(compact)==len(chosen) and next(expect,None) is None,'row count')
    if prior is not None:
        need(next(prior,None) is None,'extra old prices')
        print('independently matched 116104 N46, N66, phase and unmarked length records')
    if original is not None:
        ids,earlier_scores=original
        now=profiles.splitlines()
        for j,(i,line) in enumerate(zip(ids,earlier_scores.splitlines(),strict=True)):
            need(line==str(j).encode()+b' '+now[i].split(b' ',1)[1],
                 ('old output mismatch',j,i))
        print('old 104761 complete profiles matched after renumbering')
    print('full scores SHA256',digest(profiles))
    print('selected scores SHA256',digest(small))
    same(query.BANK,ascii_rows(compact),write)


def project(output,full=False,write=False):
    prefix='full-' if full else ''
    logs=output.splitlines()
    gaps=sorted(tuple(map(int,s.split()[1:])) for s in logs if s.startswith(b'M '))
    finite=sorted(tuple(map(int,s.split()[1:])) for s in logs if s[:2] in (b'A ',b'G '))
    labels=[tuple(map(int,s.split()[1:])) for s in logs if s.startswith(b'T ')]
    need([z[0]for z in labels]==list(range(45,1413)),'length labels')
    need(len(gaps)==len(set(gaps))==sum(x[3] for x in labels)==419,'CRT gaps')
    need(len(finite)==len(set(finite))==sum(x[-1] for x in labels)==87,'finite gaps')
    need(sum(x[1] for x in labels)==313 and all(n>=119166 for _,n in finite),'base')
    for name,vals in [('gaps',gaps),('finite',finite)]:
        same(HERE/(prefix+name+'.txt'),ascii_rows(vals),write)
    print('joint projection','full' if full else 'selected',
          'gaps',len(gaps),'finite',len(finite),'last',max(finite,key=lambda t:t[1]))
    return gaps,finite


def build(folder):
    folder=Path(folder)
    full=read(folder/'joined.double.dat')
    old=read(folder/'second_cascade.dat')
    ids=old_rows(full,old,True)
    todo=read(folder/'todo.txt')
    need(digest(todo)==TODO_SHA,'first classes')
    same(TODO,todo,True)
    package(full,read(folder/'joined.out'),list(map(int,read(folder/'chosen.txt').splitlines())),
            read(folder/'reduced.out'),read(folder/'joined.double.prices'),
            (ids,read(folder/'raw.txt')),True)
    v=project(read(folder/'full-combined.txt'),True,True)
    w=project(read(folder/'reduced-combined.txt'),False,True)
    need(v==w,'projection changed')


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build-from',type=Path,required=True)
    build(ap.parse_args().build_from)
