"""Cross-check profile coverage, the two logs, and the V input."""
from pathlib import Path
from corridor_check import blank_cycle, profiles, need
from ports import process, route

def main():
    word, row = blank_cycle()
    root = Path(__file__).resolve().parent
    need(word in (root/"last12.cpp").read_text(encoding="utf8"))
    need(word in (root/"corridor.cpp").read_text(encoding="utf8"))
    total, cases = profiles(12, row)
    data = Path(__file__).with_name("width12-check.txt").read_text().splitlines()
    need(total == 449 and len(cases) == 145 and data[-1] == "PASS")
    allowed = set()
    seen = set()
    nodes = steps = peak = 0
    for line in data[:-2]:
        p = line.split()
        if p[0] == "open":
            key = int(p[2]),p[1]
            allowed.add(key)
        else:
            key = int(p[1]),p[0]
            t,n,m,r = map(int, p[2:])
            need(0 <= t <= 3 and 0 < n <= m and 0 <= r <= 14)
            nodes += n
            steps += m
            peak = max(peak,r)
        need(key not in seen)
        seen.add(key)
    need(seen == cases)
    need(allowed == {(0,"0000000000000"),(0,"0000003112221")})
    print("profiles",total,len(cases),"excluded",len(cases)-len(allowed))
    print("boards",nodes,"steps",steps,"maximum relative height",peak)

    second = (root/"last12-check.txt").read_text().splitlines()
    need(len(second)==3 and second[-1]=="PASS")
    checked = set()
    for line in second[:-1]:
        mask,phase,t,states,n,steps_label,m,peak_label,r,high,k,locks,l,delayed,z,onset,e,before,p,halves,x,y,tiles,j = line.split()
        need((phase,states,steps_label,peak_label,high,locks,delayed,onset,before,halves,tiles) ==
             ("phase","states","steps","peak","reaches_16","locks","delayed","max_onset","max_before","halves","tiles"))
        need((0,mask) in allowed and (z,e,p)==("0","0","-1"))
        checked.add((0,mask))
        need(0 < int(n) <= min(4096*int(j),int(x)*int(y)))
        if mask == "0"*13:
            need((t,r,k,l)==("0","15","703286","703286"))
        else:
            need((t,r,k,l)==("2","14","0","0"))
        nodes += int(n)
        steps += int(m)
    need(checked == allowed and (nodes,steps)==(875814031,23932901387))
    print("final profile count",len(cases),"boards",nodes,"steps",steps)

    # Rebuild the substrate for the known 116-bit period from the initial
    # trajectory. This check does not assume that the period is five-legal.
    seed = {(-145 + i%4, -116 + i//4) for i in range(16) if 0x453A >> i & 1}
    a, b = process(seed)
    need(a["period"] == 104 and b["period"] == 116 and b["drift"] == (2,2))
    origin = route((0,0,0),a["bits"])[-1]
    old = route(origin,a["cycle"])
    arrival = (*a["marker"],old[a["alpha"]%104][2])
    start = route(arrival,b["bits"])[-1]
    new = route(start,b["cycle"])
    lo,hi = min(x-y for x,y,_ in new),max(x-y for x,y,_ in new)
    masks = [0]*13
    for x,y,_ in old[:-1]:
        if lo <= x-y <= hi:
            masks[x-y-lo] ^= 1 << (y%2)
    raw = "".join(map(str,masks))
    canonical = min(raw,raw.translate(str.maketrans("12","21")))
    need(hi-lo == 12 and lo % 2 == 0 and canonical == "0000003112221")
    need(a["interval"] == (lo+6,lo+16))
    w = b["cycle"]
    need(sum((w+w)[i:i+5] == "01010" for i in range(116)) == 1)
    print("V interval",lo,hi,"prior W",*a["interval"],"profile",raw,"canonical",canonical)
    print("PASS")


if __name__=="__main__":
    main()
