"""Optional direct Cartesian cross-check of the 918 angular roots.

Only the short table and the wave word are read. All headings and integer
positions are recomputed with quarter turns in the complex plane.
"""
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
V = (ROOT/"wave.txt").read_text(encoding="ascii").strip()
WORDS = {r:{(W+W)[i:i+r] for i in range(104)} for r in range(6,11)}


def require(ok,*why):
    if not ok:
        raise ValueError(why or ("check failed",))


def audit(row):
    x,y,a,b,c,d,e,s,t,g,h,u,v,cut,angle,phase,*costs = row
    sites = {complex(x,y),complex(a,b),complex(c,d)}
    require(len(sites) == 3 and angle in range(4))
    ink = sites.copy()
    z = 0j
    face = 1j
    bits = []
    positions = []
    directions = []
    for i in range(e+624):
        if i == e:
            before = ink.copy()
        if i == e+104:
            after = ink.copy()
        positions.append(z)
        directions.append(face)
        mark = z in ink
        bits.append("1" if mark else "0")
        ink.symmetric_difference_update({z})
        face *= 1j if mark else -1j
        z += face
    word = "".join(bits)
    require(sites <= set(positions))
    require(0 <= phase < 104 and word[e:] == (W*7)[phase:phase+624])
    require(e == 0 or word[e-1] != W[phase-1])
    drift = positions[e+104]-positions[e]
    require(abs(drift.real) == abs(drift.imag) == 2 and directions[e] == directions[e+104])
    def label(z):
        return (z.real*drift.imag-z.imag*drift.real,z.real%2)
    def project(z):
        return z.real*drift.real+z.imag*drift.imag
    first = {}
    for z in positions[e:e+104]:
        tag = label(z)
        first[tag] = min(first.get(tag,10**12),project(z))
    require(all(project(z) < first.get(label(z),10**12)+8
                for z in after ^ {q+drift for q in before}))

    D = (-12-12j)*(-1j)**angle
    def H(z):
        return (z.real*D.real+z.imag*D.imag)/12
    level = list(map(H,positions))
    require(cut > 0 and max(level[:s+624]) < cut)
    require(min(level[t-624:g+624]) >= cut+24)
    require(max(level[h-624:u+1780]) < cut)
    require(min(level[v-1780:]) >= cut+24)
    require(min(H(complex(x,y)),H(complex(a,b))) >= cut+24 and H(complex(c,d)) < cut)
    require(0 <= s < t <= g < h <= u < v <= e)
    for lo,hi,period,stride,delta in ((s,t,W,624,D),(g,h,W,624,-D),(u,v,V,1780,D)):
        require(hi-lo >= 2*stride)
        j = (period*2).find(word[lo:lo+len(period)])
        require(j >= 0 and word[lo:hi] == (period*((hi-lo)//len(period)+2))[j:j+hi-lo])
        if period == W:
            require((not lo or word[lo-1] != W[j-1]) and word[hi] != W[(j+hi-lo)%104])
        require(all(positions[i+stride]-positions[i] == delta and
                    directions[i+stride] == directions[i] for i in range(lo,hi-stride)))
    for r,n in enumerate(costs,6):
        require(sum(word[i:i+r] not in WORDS[r] for i in range(e)) == n,r,n)


def main():
    lines = (ROOT/"short.txt").read_text(encoding="ascii").splitlines()
    require(len(lines) == 918 and len(V) == 1780 and (V+V).find(V,1) == 1780)
    rate = [sum((V+V)[i:i+r] not in WORDS[r] for i in range(1780)) for r in range(6,11)]
    require(rate == [163,346,554,747,918])
    print("Period increments",rate)
    summaries = Counter()
    for i,line in enumerate(lines):
        row = tuple(map(int,line.split()))
        require(len(row)==21 and row[-1]%918 == i)
        audit(row)
        summaries[row[14]] += 1
    print("Cartesian replay by angle",dict(sorted(summaries.items())))
    print("PASS")


if __name__ == "__main__":
    main()

