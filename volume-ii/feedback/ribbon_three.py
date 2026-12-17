"""Three-class ribbon certificate. Integer arithmetic only."""
from fractions import Fraction as F
from itertools import product

from ribbon import ROWS, check_ink, require

# The row for each slope gives a common scale n, two color weights, three
# drift weights, 2 x 6 x 4 two-cell potentials and 3 x 2 x 2 flow rows.
TABLE = {1: (60,
     (60, 0),
     (180, -75, 122),
     (((30, 0, 30, 0),
       (30, 0, 60, 0),
       (0, 0, 0, 20),
       (0, 0, 0, 0),
       (0, 0, 25, 0),
       (15, 0, 15, 0)),
      ((0, 0, 30, 0), (0, 0, 0, 0), (30, 0, 60, 30), (0, 0, 0, 0), (0, 0, 35, 0), (0, 0, 0, 15))),
     ((120, 120, 120, 120, 150, 150, 60, 80, 150, 180, 120, 120, 120),
      (0, 0, 0, 0, 30, 30, 30, 60, 30, 35, 0, 0, 0),
      (120, 120, 120, 120, 150, 90, 150, 180, 150, 95, 150, 120, 120),
      (0, 0, 0, 0, 30, 60, 30, 0, 30, 60, 15, 0, 0),
      (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
      (30, 30, 30, 30, 0, 15, 20, 5, 30, 40, 30, 30, 30),
      (0, 0, 0, 0, 0, 0, 0, 15, 0, 0, 0, 0, 0),
      (30, 30, 30, 30, 30, 0, 0, 60, 30, 20, 45, 30, 30),
      (80, 80, 80, 80, 94, 116, 48, 40, 92, 104, 66, 88, 80),
      (0, 0, 0, 0, 14, 26, 18, 20, 7, 0, 0, 0, 0),
      (80, 80, 80, 80, 94, 56, 108, 100, 87, 59, 96, 80, 80),
      (0, 0, 0, 0, 14, 26, 8, 0, 0, 24, 0, 0, 0))),
 -1: (540,
      (0, 540),
      (-1420, 615, -900),
      (((150, 0, 150, 0),
        (0, 0, 0, 0),
        (0, 0, 690, 0),
        (0, 0, 0, 0),
        (270, 0, 540, 270),
        (0, 0, 0, 0)),
       ((30, 0, 390, 0),
        (380, 0, 540, 160),
        (0, 210, 60, 270),
        (70, 0, 0, 0),
        (0, 0, 0, 225),
        (0, 0, 0, 0))),
      ((0, 0, 0, 0, 240, 440, 540, 690, 0, 540, 470, 130, 0),
       (0, 0, 0, 0, 240, 140, 540, 0, 0, 0, 470, 130, 0),
       (0, 0, 0, 0, 240, 710, 760, 570, 70, 315, 470, 130, 0),
       (0, 0, 0, 0, 240, 290, 0, 150, 0, 540, 470, 130, 0),
       (0, 0, 0, 0, 0, 0, 0, 0, 0, 195, 0, 0, 0),
       (0, 0, 0, 0, 0, 0, 0, 420, 0, 0, 0, 0, 0),
       (0, 0, 0, 0, 0, 0, 195, 0, 15, 0, 0, 0, 0),
       (0, 0, 0, 0, 0, 0, 110, 0, 85, 0, 0, 0, 0),
       (0, 0, 0, 0, 0, 330, 230, 180, 0, 270, 360, 0, 0),
       (0, 0, 0, 0, 0, 30, 230, 20, 0, 90, 360, 0, 0),
       (0, 0, 0, 0, 60, 240, 450, 420, 0, 45, 0, 180, 0),
       (0, 0, 0, 0, 60, 210, 50, 0, 0, 270, 0, 180, 0)))}


def inspect(s):
    ink = ROWS[s][0]
    check_ink(s,ink)
    scale, coeff, drift, states, flow = TABLE[s]
    require(scale > 0 and scale % 6 == 0 and min(coeff) >= 0)
    require(len(states) == 2 and len(flow) == 12 and len(drift) == 3)
    require(all(len(r) == 13 for r in flow))
    for p in (0,1):
        require(len(states[p]) == 6)
        for z, values in enumerate(states[p]):
            lo = 2*z - 3
            mask = int(lo in ink[p]) + 2*int(lo+1 in ink[p])
            require(len(values) == 4 and min(values) >= 0 and values[mask] == 0)

    def phi(c,p,i,h):
        idx = max(-6,min(i,6)) + 6
        return flow[4*c + 2*p + int(h < 0)][idx]

    for c in (0,1,2):
        checked = tight = 0
        for i,p,h,e,t in product(range(-7,8),(0,1),(1,-1),(1,-1),(1,-1)):
            j = 2*i - int(s == -1)
            motion = (e-s*t)//2
            bound = 7*(scale//2)*int(t > 0) + drift[c]*motion
            bound += phi(c,p,i,h) - phi(c,1-p,i+motion,t)
            need = (scale*(-t),scale*3*t,scale//3)[c]
            moves = ((j,h*e),(j+e,-t*e))
            # Equation (3) uses the color decrease at cells initially white.
            for multiplier, (y,val) in zip(coeff,moves):
                if y not in ink[p]:
                    bound += multiplier*val
            # Enumerate the joint pre-state of every two-cell window hit.
            ids = sorted({(y+3)//2 for y,val in moves if -3 <= y <= 8})
            seen = 0
            for before in product(range(4),repeat=len(ids)):
                old = dict(zip(ids,before))
                new = old.copy()
                for y,val in moves:
                    if not -3 <= y <= 8:
                        continue
                    z,bit = divmod(y+3,2)
                    if 2*((old[z] >> bit)&1)-1 != val:
                        break
                    new[z] ^= 1 << bit
                else:
                    cost = sum(states[p][z][old[z]] - states[p][z][new[z]] for z in ids)
                    require(need <= bound+cost,s,c,i,p,h,e,t,old)
                    tight += int(need == bound+cost)
                    seen += 1
            require(seen>0)
            checked += seen
        print("slope",s,"class",c,"tested",checked,"tight",tight)
        require(checked==376)


def algebra():
    require(F(3,50) + F(3,25) <= F(1,5))
    require(F(3,50) + F(1,10) <= F(1,6))
    require(F(7,2)*F(8,7) == 4)
    require(F(67,65) < F(8,7))
    require(F(67,65)*40 < 54)
    require(F(171,2)-57 == F(171,6))
    require((F(171,2)-52) == F(67,65)*(F(171,2)-53))
    print("coefficient checks passed")


if __name__ == "__main__":
    for slope in (1,-1):
        inspect(slope)
    algebra()
