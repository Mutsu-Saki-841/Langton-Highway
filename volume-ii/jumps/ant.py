"""CLI for an exact highway-skipping Langton orbit in integer coordinates."""
from pathlib import Path
from engine import Orbit,W,M,cart
import argparse,json,sys

def summary(x,widths,at):
    out=dict(status='settled' if x.tail is not None else 'budget exceeded',
             steps_before_check=x.t,direct_reads=x.t-x.jumped,skipped=x.jumped,
             jumps=x.shortcuts,defects21_seen=len(x.bad),
             pose=(*cart(*x.p),x.h),
             black_cells_at_check=x.board.blacks,
             long_segments_at_check=x.board.long)
    if x.tail is not None:
        out.update(entry=x.E,phase_at_entry=(x.tail-x.t+x.E)%M,
                   counts={str(r):x.count(r) for r in widths})
    else:
        f=x.bad[-1]
        out.update(last_bad21=dict(end=f.end,x=f.x,y=f.y,heading=f.heading,bits=f'{f.word:021b}'))
    if at:out.update(visits={str(t):x.visit(t) for t in at})
    return out
def stream(x):
    for t,c in zip(x.starts,x.chunks,strict=True):
        yield (t,c[0],*cart(*c[1]),*c[2:])
def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('initial',help='JSON [[x1,y1],...] or @path')
    p.add_argument('--bad',type=int,default=100000,help='return a prefix at the (bad+1)st illegal 21-window')
    p.add_argument('--widths',nargs='+',type=int,default=[5,8,9,14,21,104])
    p.add_argument('--at',nargs='+',type=int)
    p.add_argument('--gate',choices=[20,104],type=int,default=104)
    p.add_argument('--save',type=Path,help='write the compressed orbit in JSON lines')
    a=p.parse_args()
    raw=Path(a.initial[1:]).read_text('utf-8-sig') if a.initial.startswith('@') else a.initial
    S=json.loads(raw)
    if not isinstance(S,list) or not all(isinstance(z,list) and len(z)==2 for z in S):p.error('expect integer pairs')
    if a.bad<0 or min(a.widths)<1 or (a.at and min(a.at)<0):p.error('invalid parameter')
    x=Orbit(S,a.bad).run(a.gate)
    if a.at and max(a.at)>=x.t and x.tail is None:
        p.error('requested time outside the certified prefix ending before '+str(x.t))
    print(json.dumps(summary(x,a.widths,a.at),ensure_ascii=True))
    if a.save:
        with a.save.open('w',encoding='ascii',newline='\n') as fp:
            print(json.dumps(dict(initial=S,period=W,gate=a.gate)),file=fp)
            for row in stream(x):print(json.dumps(row),file=fp)
if __name__=='__main__':main()
