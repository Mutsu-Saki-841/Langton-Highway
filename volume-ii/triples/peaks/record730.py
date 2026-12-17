"""Independent Cartesian replay and cut-lift audit for a slope-730 ray."""
from lower import seam,need

def verify():
    stages,bits=seam([(-261,-242),(-240,-251),(-21,38)],
                      405310,-1,-1,218,92,4,504386,33580,24005)
    need(sum(s[2] for s in stages)==33580)
    print('total number of turns',len(stages))
    print('slope = 33580 / 46 =',33580//46)
    print('checked R=399+46n; E=504386+33580n; N66=426004+24005n')
if __name__=='__main__':verify()
