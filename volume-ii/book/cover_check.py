"""Reproduce the board on the cover. No data files or third-party modules."""
from collections import Counter

S = ((-84,-56), (7,-164), (123,-55))
TIMES = (9977,13424,21457,30066,45644,50400)


def need(a,*msg):
    if not a:
        raise ValueError(msg)


def run(seeds, steps):
    p, d = 0j, 1j
    cells = {complex(x,y) for x,y in seeds}
    path, word, first = [], bytearray(), {}
    for t in range(steps):
        b = p in cells
        path.append((int(p.real),int(p.imag)))
        first.setdefault(path[-1],t)
        word.append(int(b))
        d *= 1j if b else -1j
        cells.symmetric_difference_update([p])
        p += d
    path.append((int(p.real),int(p.imag)))
    return path, bytes(word), first


def data():
    W = run((),10081)[1][9977:]
    p,w,f = run(S,TIMES[-1])
    need(tuple(f[z] for z in S)==TIMES[1:4])
    E = TIMES[4]
    a = E+2
    need(w[E:a]==W[-2:] and w[E-1]!=W[-3])
    need(w[a:]==(W*46)[:len(w)-a])
    # In the direction (2,-2) a whole cycle increases H=x-y by four.
    # Once clear of the prefix, only the preceding two cycles can touch
    # the current one. Check enough of that region for induction.
    H = lambda z:z[0]-z[1]
    old = max(map(H,p[:a]+list(S)))
    need(old==220 and H(p[a])==198)
    for j in range(12):
        t = a+104*j
        need(p[t]==(127+2*j,-71-2*j))
        need(min(map(H,p[t:t+104]))==198+4*j)
        need(max(map(H,p[t:t+104]))==208+4*j)
    need(198+6*4>old and 10<3*4)
    need(len({(W*2)[i:i+104] for i in range(104)})==104)
    return p,w,f,W


def main():
    p,w,f,W = data()
    for z in S:
        print("contact",z,f[z])
    print("E",TIMES[-2],"phase zero",TIMES[-2]+2,"drift",(2,-2))
    for t in TIMES:
        print("read",t,p[t],"visited strictly before",len(set(p[:t])),
              "earlier black reads",sum(w[:t]))
    for r in (5,8,9,10,21):
        n = sum(w[i:i+r] not in W*2 for i in range(TIMES[-2]))
        print("defects",r,n)
    print("All checks passed.")


if __name__=="__main__":
    main()
