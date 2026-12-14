"""Generate all 31 intervals from only the short tables in the manuscript.

No period lengths or phase labels are input. With --print emit the rows
to stdout. With no arguments compare them to the text of waves.dat.
"""
from hashlib import sha256
from pathlib import Path
import argparse
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from three import replay,check

FIRST = (
    (213622,160),(171814,166),(185717,179),(154203,300),(177430,149),(173490,153),
    (177686,147),(190225,166),(218270,188),(157855,300),(195841,149),(191901,153),
    (196097,147),(208477,211),(179466,179),(161507,300),(224756,220),(270908,266),
)
MORE = (
    (427,413,415,438,3,15,197791,2,162,24),
    (-510,-487,-491,-500,-11,28,246415,0,232,144),
    (510,-525,501,-526,18,8,274530,3,322,144),
    (-455,-431,-499,-418,-46,-26,323738,0,335,144),
    (-502,518,-500,502,1,15,251409,1,263,144),
    (-419,-401,-427,-408,-24,5,268756,0,303,144),
    (-413,-394,-358,-406,-9,-7,227084,0,195,72),
    (-412,-389,-392,-407,22,5,189458,0,185,72),
    (-409,428,-400,448,11,12,233009,1,119,72),
    (-411,-384,-385,-381,21,-12,200000,0,225,48),
    (-408,-389,-412,-396,-33,-18,254607,0,198,72),
    (-419,-392,-397,-401,19,-23,271346,0,165,48),
    (-687,-668,-639,-660,25,4,452314,0,400,240),
)


def roots():
    for k,(e,c) in enumerate(FIRST):
        yield (-411-2*k,-384-2*k,-410-2*k,-386-2*k,-20,-13,e,0,c,72)
    yield from MORE


def recover(root):
    sites = tuple(zip(root[:6:2],root[1:6:2]))
    e,angle,cut,width = root[6:]
    text,pos,head,phase,_,_ = replay(sites,e)
    step = (-2-2j)*(-1j)**angle
    delta = step*(width//4)
    def H(z):
        return int((step.real*z.real+step.imag*z.imag)/2)
    end = 0
    groups = []
    while end < e:
        t = next((i for i in range(end,e) if cut <= H(pos[i]) < cut+width),None)
        if t is None:
            break
        options = []
        for k in range(1,min(t,e-t-1)+1):
            if (pos[t+k]-pos[t] == delta == pos[t]-pos[t-k] and
                head[t-k] == head[t] == head[t+k] and
                text[t-k:t+1] == text[t:t+k+1]):
                options.append(k)
        check(len(options) == 1)
        P = options[0]
        part = text[t:t+P]
        p = (part+part).find(part,1)
        check(P%p == 0)
        def same(j):
            return (pos[j+p]-pos[j] == delta/(P//p) and
                    head[j] == head[j+p] and text[j] == text[j+p])
        a = b = t
        check(same(t))
        while a > 0 and same(a-1):
            a -= 1
        while b+p < e and same(b):
            b += 1
        b += p
        check(end <= a and b-a >= 2*P)
        groups.extend((a,b,P,p))
        end = b
        delta = -delta
    return (*root,phase,len(groups)//4,*groups)


def main(show):
    rows = [recover(v) for v in roots()]
    blob = ''.join(' '.join(map(str,row))+'\n' for row in rows)
    if show:
        sys.stdout.buffer.write(blob.encode('ascii'))
        return
    check(blob == (HERE/'waves.dat').read_text(encoding='ascii'))
    print(len(rows),'rows',sum(row[11] for row in rows),'intervals')
    print('SHA256 on ASCII with LF',sha256(blob.encode('ascii')).hexdigest())
    print('PASS')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--print',action='store_true',dest='show')
    main(parser.parse_args().show)

