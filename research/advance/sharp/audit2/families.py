"""Independent affine boxes, overlap radii, cyclic counts and lower bounds."""
from geometry import R, G, M, P, Z, W, turn, feed, project, factors, check

RADII = (14,174,175,176,177,178,179)
STD = {r:factors(W,r) for r in RADII}


def span(points, coord):
    values = [project(p)[coord] for p in points]
    return min(values), max(values)


def deposit(word, pose=(0j,1j)):
    board = {}
    out = feed(board, *pose, word)
    check(out is not None, "isolated word")
    return board, out


def cost(board):
    return sum(pair[0] for pair in board.values())


def count(word):
    seq = word + R*2
    return tuple(sum(seq[i:i+r] not in STD[r] for i in range(len(word))) for r in RADII)


def cyclic(block):
    seq = block * (2+max(RADII)//len(block))
    return tuple(sum(seq[i:i+r] not in STD[r] for i in range(len(block))) for r in RADII)


def infinite(prefix):
    # Reconstruct all periods that could meet any site in the prefix.
    # Beyond them the retained history consists solely of three R copies.
    board, (z,h) = deposit(prefix)
    first, (z1,h1) = deposit(R,(z,h))
    delta = z1-z
    dy = int(delta.imag)
    check(h1 == h and abs(dy)==2, "tail direction")
    sign = dy//2
    roof = max(sign*p.imag for p in board)
    floor = min(sign*p.imag for p in first)
    last_contact = int((roof-floor)//2)
    for j in range(max(0,last_contact)+5):
        out = feed(board,z,h,R)
        check(out is not None and out==(z+delta,h), "tail conflict")
        check(int((out[0]-z).imag) == dy, "progress")
        z = out[0]
        if j==0:
            initial = cost(board)
    check(cost(board)==initial, "late black first read")
    return initial, count(prefix)


def repeated(f):
    # Prefix L, translate a fixed block A n times, then suffix B.
    # Project onto u for M, onto y for G, so that each step is positive.
    if f==1:
        left,atom,end,coord,rate = R*6+P,M,Z+R*6,0,5
    else:
        left,atom,end,coord,rate = R*6+turn(0),G,R*6,1,11
    old,base = deposit(left)
    tile,after = deposit(atom,base)
    final,_ = deposit(end,base)
    shift = project(after[0]-base[0])[coord]
    check(after[1]==base[1] and shift>0, "repeat orientation")
    a,b = span(tile,coord)
    high = span(old,coord)[1]
    low = span(final,coord)[0]
    front = max(0,1+(high-a)//shift)
    back = max(0,(b-low)//shift)
    near = (b-a)//shift
    free = max(0,1+(high-low)//shift)
    threshold = max(front,back,near,free)
    # Number of predecessor copies possibly affecting a new block.
    print("family",f,"front back near free",front,back,near,free)
    for k in range(threshold+3):
        word = left+atom*k+end
        ledger,_ = deposit(word)
        check(cost(ledger)==53+rate*k,"first-read cost")
    # The incoming R copies cost exactly 14, while every later R costs 0.
    alone,_ = deposit(R*6)
    check(cost(alone)==14, "pure run")
    length = max(RADII)-1
    nmin = (length+len(atom)-1)//len(atom)
    gain = cyclic(atom)
    expected = ((1,28,28,28,28,28,28) if f==1
                else (6,166,167,168,169,170,171))
    check(gain == expected, "cyclic step")
    print("family",f,"cyclic",gain,"after",nmin)
    for k in range(nmin+3):
        w = turn(k) if f==1 else turn(0)+G*k
        base_counts = (10,280,281,282,283,284,285)
        check(count(w)==tuple(a+k*b for a,b in zip(base_counts,gain)), "counts")
        check(w[:length]==(R*2)[:length], "seam")


def bounds():
    # Local ranges in u, y and -7x-5y. The end Z and all M's are
    # evaluated in the frame after P, and G/R from a southern heading.
    def data(w,d=1j):
        board, (z,h) = deposit(w,(0j,d))
        return project(z),h,tuple(span(board,k) for k in range(3))
    m = data(M,-1)
    p = data(P)
    z = data(Z,-1)
    g = data(G,-1j)
    r = data(R,-1j)
    t = data(turn(0))
    check(p[:2]==((1,-3,-13),-1) and p[2][:2]==((-1,9),(-5,3)), "P")
    check(m[0][:2]==(4,0) and m[1]==-1 and m[2][:2]==((-2,5),(-3,0)), "M")
    check(z[0][:2]==(19,5) and z[1]==-1j and z[2][:2]==((-2,23),(-3,7)), "Z")
    check(t==((20,2,-136),-1j,((-1,24),(-6,4),(-162,3))), "T0")
    check(g==((2,7,0),-1j,((-9,3),(-3,8),(-5,65))), "southern G")
    check(r==((0,2,4),-1j,((-9,1),(-3,3),(-3,61))), "southern R")
    # The closed y-ranges of the final G and third following R meet
    # at an endpoint. Check the actual footprint in the common row.
    end_g, (tip, h) = deposit(G, (0j,-1j))
    overlaps = []
    for k in range(4):
        period, (tip, h) = deposit(R, (tip,h))
        overlaps.append(len(end_g.keys() & period.keys()))
        if k==2:
            check({p.real for p in end_g if p.imag==8}=={-6,-5} and
                  {p.real for p in period if p.imag==8}=={-12,-11},
                  "boundary row")
    check(overlaps == [13,0,0,0], "G to R seam")
    print("intersections of last G with next four R",overlaps)
    check(cyclic(R)==(0,)*7, "standard counts")
    check(all(cost(deposit(R*n)[0])==14 for n in range(1,7)), "R first reads")


def box(f,kind,j):
    # All four returned endpoints are affine in j for each fixed parity.
    a,b = (258,256) if f==1 else (376,512)
    n = j//2
    u,v,s = (-16*n,-b*n,1) if j%2==0 else (20+16*n,a+b*n,-1)
    L = 20+16*j
    if kind=="A":
        lo,hi = -1,L+4
        low,high = (-6,4) if f==1 else (-162,3)
    else:
        lo,hi = L-9,L+1
        low,high = (-1,a+b*j+1) if f==1 else (-139,a+b*j+57)
    return (tuple(sorted([u+s*lo,u+s*hi])),tuple(sorted([v+s*low,v+s*high])))


def separation(f):
    # i=2h+p, j=i+gap+2d with h,d >= 0. For each row choose the
    # appropriate axis, and bound an affine difference coefficientwise.
    for a,b,coord,gaps in (("A","A",1,(1,2)),("R","R",0,(1,2)),
                           ("A","R",0,(1,2)),("R","A",1,(2,3))):
        constants=[]
        for parity in (0,1):
            for gap in gaps:
                def diff(h,d,swap):
                    i = 2*h+parity
                    j = i+gap+2*d
                    s = box(f,a,i)[coord]
                    t = box(f,b,j)[coord]
                    return s[0]-t[1] if swap else t[0]-s[1]
                swap = diff(0,0,False) <= 0
                c = diff(0,0,swap)
                check(c>0 and diff(1,0,swap)>=c and diff(0,1,swap)>=c,
                      (f,a,b,parity,gap))
                constants.append(c)
        print("family",f,"box gap",a+b,min(constants))


def main():
    bounds()
    cases = [(turn(0),[53,10,281,282,283,284]),
             (turn(1),[58,11,309,310,311,312]),
             (turn(0)+G,[64,16,448,450,452,454]),
             (turn(0)+R*3+turn(3),[107,23,646,648,650,652]),
             (turn(0)+R*25+turn(0)+G*6,[158,56,1564,1572,1580,1588])]
    for w,expected in cases:
        mass,n = infinite(w)
        check([mass,n[0],*n[2:6]]==expected, "witness")
        print("witness",*expected)
    for f in (1,2):
        repeated(f)
        separation(f)
        for n in (1,2,4,7):
            w = "".join((turn(4*j) if f==1 else turn(0)+G*(8*j))+
                        R*(128*(j+1)) for j in range(n))
            mass,nums = infinite(w)
            t = n*(n-1)//2
            K = 10*n+(4 if f==1 else 48)*t
            check(mass == 14+39*n+(20 if f==1 else 88)*t, "sample seed")
            goal = tuple(28*K+(r-174)*n if f==1 else
                         (r+106)*n+8*(r-8)*t for r in RADII[1:])
            check(nums==(K,*goal), "sample counts")
            print("sample",f,n,mass,*nums)
    print("PASS")


if __name__=="__main__":
    main()
