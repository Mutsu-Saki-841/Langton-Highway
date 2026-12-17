"""Plot the finite breakpoints and the proven infinite tail of Theorem II.10.1."""
from pathlib import Path
import argparse

HERE = Path(__file__).resolve().parent
TABLE = HERE.parent / 'volume-ii/triples/peaks/entry.txt'


def figure():
    rows = [list(map(int, line.split()[:2])) for line in TABLE.read_text().splitlines()]
    assert len(rows) == 39 and rows[-1] == [1088, 983498]
    assert all(r < s and a < b for (r, a), (s, b) in zip(rows, rows[1:]))
    assert max(e-730*r for r, e in rows) == 631910
    points = [(0, 9977)] + [(r, e) for r, e in rows]
    for r in range(1089, 1320, 46):
        points.append((r, 504386 + 33580*((r-399)//46)))
    assert points[40] == (1089, 1008086)
    g = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 342" role="img">',
         '<title>J₃(R) · maximum entry time with at most three black cells</title>',
         '<rect width="1120" height="342" rx="12" fill="#081c29"/>',
         '<g font-family="Arial,sans-serif" fill="#f8eed7" font-size="19">']

    def text(x,y,t,c='#f8eed7',size=18,anchor='start'):
        g.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" text-anchor="{anchor}">{t}</text>')

    def line(d,c,width=2,dash='none'):
        g.append(f'<path d="{d}" stroke="{c}" stroke-width="{width}" stroke-dasharray="{dash}" fill="none"/>')

    gold, teal, pale = '#ffc96b', '#6ddace', '#abc0cb'
    for left, right, r0, r1, y0, y1 in [(84,533,0,1200,0,1600000),(664,1080,1043,1296,950000,1170000)]:
        def x(r):
            return round(left+(right-left)*(r-r0)/(r1-r0),2)
        def y(e):
            return round(284-212*(e-y0)/(y1-y0),2)
        line(f'M{left} 66V284H{right}', '#59717e', 1.2)
        for tick in ([0,400,800,1200] if not r0 else [1089,1135,1181,1227,1273]):
            line(f'M{x(tick)} 70V289', '#304753', 1)
            text(x(tick),310,str(tick),pale,16,'middle')
        text(right+(13 if r0 else 35),310,'R',pale,16)
        for e in ([500000,1000000,1500000] if not r0 else [1000000,1100000]):
            line(f'M{left} {y(e)}H{right}', '#304753', 1)
            text(left-10,y(e)+5,f'{e/1000000:g} M',pale,16,'end')
        value = max(e for r,e in points if r<=r0)
        d = f'M{left} {y(value)}'
        for r,e in points:
            if r0<r<=r1:
                d+=f'H{x(r)}V{y(e)}'
        line(d+f'H{right}', gold, 3)
        if not r0:
            text(32,40,'J₃(R)',gold,24)
            text(240,40,'730 R + 631,910',teal,21)
            line('M182 34h46',teal,2.5,'6 4')
            line(f'M{left} {y(631910)}L{right} {y(730*r1+631910)}',teal,2.5,'6 4')
            g.append(f'<circle cx="{x(178)}" cy="{y(761850)}" r="5" fill="{teal}"/>')
            line(f'M{x(178)} {y(761850)-9}v-50h25',teal,1.5)
            text(181,130,'(178, 761 850)',teal,18)
        else:
            text(635,40,'J₃(R + 46) = J₃(R) + 33,580',gold,23)
            line(f'M{x(1089)} {y(1008086)-8}v-64h18',teal,1.5)
            text(784,158,'1,008,086',teal)
            text(680,275,'983,498',pale,16)
    g.append('</g></svg>')
    return ('\n'.join(g)+'\n').encode('utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    svg = HERE/'staircase.svg'
    data = figure()
    if args.write:
        svg.write_bytes(data)
    if svg.read_bytes() != data:
        raise SystemExit('staircase.svg differs')
    print('PASS 39 breakpoints and the plotted tail. No upper bound was reproved.')
