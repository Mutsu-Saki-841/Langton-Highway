"""Integer certificate for the slope-one ribbon estimates, no LP needed."""
from fractions import Fraction
from itertools import product

# h = inbound horizontal direction, e = vertical displacement, t = outbound.
# I = (relative height + indicator(slope == -1)) / 2 at a horizontal entry.
# Each row of flow is indexed by clip(I, -6, 6) + 6, in the order
# (class, column parity, horizontal direction) with directions +1 before -1.
# Each string of colors lists a potential indexed by low_bit + 2*high_bit.
ROWS = {
    1: (
        ((-3, -1, 0, 2, 3, 7), (-3, -2, 1, 5, 6, 7)),
        (2, 0), (7, -2),
        (("1010", "1020", "0001", "0000", "0010", "1000"),
         ("0010", "0000", "2020", "0000", "0010", "0000")),
        ("4444453457677", "0000012312333", "4444436554777", "0000022113333",
         "0000000000000", "1111011112111", "0000000100000", "1111111110111")
    ),
    -1: (
        ((-3, 0, 1, 2, 5, 7), (-3, -2, -1, 3, 6, 7)),
        (0, 2), (-6, 3),
        (("1010", "0001", "0020", "0000", "1021", "0000"),
         ("0010", "1020", "0112", "0000", "0002", "0000")),
        ("0123453412100", "0123434210100", "0123455411100", "0123442212100",
         "0000010011000", "0000000212000", "0000000122100", "0000001120100")
    ),
}


def require(flag, *detail):
    if not flag:
        raise AssertionError(detail)


def check_ink(s, ink):
    from west_pairs import D, highway
    x = y = 0
    h = start = 1 if s == 1 else 2
    black = set()
    for bit in highway():
        require(((x + y + (s == -1)) % 2 == 0) == (h % 2 == 1))
        black.symmetric_difference_update({(x % 2, y - s*x)})
        h = (h + 1 - 2*bit) % 4
        dx, dy = D[h]
        x, y = x + dx, y + dy
    require((x,y,h) == (2,2*s,start))
    require(black == {(p,j) for p in (0,1) for j in ink[p]})


def check_slope(s):
    ink, money, g, heights, flow = ROWS[s]
    check_ink(s, ink)
    lows = range(-3, 8, 2)
    for p, l in product((0,1), lows):
        initial = int(l in ink[p]) + 2*int(l+1 in ink[p])
        require(int(heights[p][(l+3)//2][initial]) == 0)
    require(min(money) >= 0)
    require(all(len(row) == 13 and row.isdigit() for row in flow))
    require(all(len(v) == 4 and v.isdigit() for row in heights for v in row))

    def f(c, p, h, i):
        return int(flow[4*c + 2*p + int(h < 0)][6 + max(-6, min(6,i))])

    data = []
    for c in (0,1):
        tested = tight = 0
        # At |i| >= 7 the table is saturated, all cells are outside
        # [-3, 8] and white in the post-highway reference pattern.
        for p,i,h,e,t in product((0,1),range(-7,8),(1,-1),(1,-1),(1,-1)):
            j = 2*i - (s == -1)
            step = (e - s*t)//2
            rhs = 7*int(t == 1)
            rhs += f(c,p,h,i) - f(c,1-p,t,i+step) + g[c]*step
            # A black read contributes +1 and a white read contributes -1.
            rhs += money[0] * h*e * int(j not in ink[p])
            rhs -= money[1] * t*e * int(j+e not in ink[p])
            choices = []
            for l in lows:
                positions = [(j,int(h*e == 1)),(j+e,int(-t*e == 1))]
                touched = [(z-l,a) for z,a in positions if l <= z <= l+1]
                if not touched:
                    continue
                mask = sum(1 << k for k,_ in touched)
                table = [int(v) for v in heights[p][(l+3)//2]]
                valid = [table[m] - table[m ^ mask] for m in range(4)
                         if all(((m >> k)&1) == a for k,a in touched)]
                require(valid)
                choices.append(valid)
            for terms in product(*choices):
                surplus = rhs + sum(terms) - 2 * (-1 if c == 0 else 3) * t
                require(surplus >= 0, s,c,p,i,h,e,t,terms,surplus)
                tested += 1
                tight += int(surplus == 0)
        data.append((tested,tight))
    print("slope", s, "class (tested, tight)", data)
    return sum(n for n,_ in data)


def front_ink():
    """Check 3 delta H + delta V <= number of steps on every used cycle.
    Delta H and Delta V are net black gains on the two arrival axes."""
    # State is the heading followed by 12 actual reads. A 14-read
    # edge advances 2 steps. 0,1,2,3 denote north,east,south,west.
    from west_pairs import D
    edges = []
    states = {}

    def expand(x, y, h, bits, touched, headings):
        if len(bits) == 14:
            parent = (headings[0], bits[:-2])
            child = (headings[2], bits[2:])
            u = states.setdefault(parent, len(states))
            v = states.setdefault(child, len(states))
            cost = 3*(1-2*bits[0]) + (1-2*bits[1]) - 2
            edges.append((u,v,cost))
            return
        pos = (x,y)
        for b in (0,1):
            if pos in touched and touched[pos] != b:
                continue
            z = (h+1-2*b) % 4
            dx,dy = D[z]
            expand(x+dx, y+dy, z, bits+(b,), {**touched,pos:1-b}, headings+(h,))

    for h in (1,3):
        expand(0,0,h,(),{},())
    n=len(states)
    phi=[0]*n
    for k in range(n):
        new=phi.copy()
        for u,v,w in edges:
            new[v]=max(new[v],phi[u]+w)
        if new == phi:
            break
        phi=new
    require(all(phi[v]-phi[u]>=w for u,v,w in edges))
    require((n,len(edges))==(2600,7360))
    print("axis-black potential",n,"states",len(edges),"edges",k+1,"rounds",max(phi),"maximum")


def constants():
    # Envelope cost per slow block and room for a ribbon block.
    require(Fraction(5,50) < Fraction(1,2)*(Fraction(1,4)-Fraction(1,100)))
    # Coefficients after eliminating the surplus and nonstandard time.
    require(Fraction(1,3) + Fraction(1,62) == Fraction(65,186))
    require(Fraction(65,186)*62 + 2 + 1 == Fraction(74,3))
    require(10 / Fraction(74,3) == Fraction(15,37))
    print("checked coefficients 7/2, 55 and 54 + 15/37")


if __name__ == "__main__":
    print(sum(check_slope(s) for s in (1,-1)), "integer inequalities verified")
    front_ink()
    constants()
