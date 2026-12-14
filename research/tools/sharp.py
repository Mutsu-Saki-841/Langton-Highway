"""Verify the common threshold in SHARP.md. Python 3.10+, standard library.

The default verifies the saved summaries and exact endpoint inequalities.
For arbitrary-size radius and length use e.g. --at 1664 6. Regenerating the
full underlying finite search is a separate step in REPRODUCE.md.
"""
import argparse
import csv
import gzip
import json
from pathlib import Path
from witness import W, require, SHORT5, trace

DATA = Path(__file__).resolve().parents[1]/'data'
OUT = DATA/'sharp.json'
A = (6165, 6925, 6941, 7501)
Q0 = 75
R0 = 164 + 20*Q0


def table(name):
    path = DATA/name
    opener = gzip.open if name.endswith('.gz') else open
    with opener(path, 'rt', encoding='ascii', newline='') as f:
        yield from csv.DictReader(f)


def law():
    rows = {}
    for row in table('long-law.csv'):
        r = int(row['r'])
        v, g = int(row['d_V']), int(row['d_G'])
        roots = [int(row[f'N_j{i}_q0']) for i in range(10)]
        margin = roots[9]-max(roots[:9])-g
        require(margin == int(row['margin']) > 0 and g > 10*v, ('residue margin', r))
        require(r not in rows, 'repeated length')
        rows[r] = (roots[9], g, v)
    require(sorted(rows) == list(range(5, 105)), 'missing length')
    require(rows[104][:2] == (153468, 2752), 'join at 104')
    return rows


def long_value(rows, q, r):
    if r < 104:
        z, g, _ = rows[r]
        return z + g*q
    return 180588 + 6912*q - sum(max(0, 1040*q+a-r+1) for a in A)


def check_finite():
    """Reaggregate all square rows. Compare length ten with the original pass."""
    shapes = {r['mask']: tuple(int(r[k]) for k in ('max_base_E','max_base_D','Dx','Dy'))
              for r in table('shapes.csv.gz') if r['group'] == '4x4'}
    require(len(shapes) == 57856 and max(v[0] for v in shapes.values()) == 320197,
            'finite onset bound')
    require(sum(v[0]>=190000 for v in shapes.values()) == 270, 'screened masks')
    maxima = {}
    for row in table('windows.csv.gz'):
        if row['group'] != '4x4':
            continue
        m = row['mask']
        e, *last = shapes.pop(m)
        prev = 0
        for r in range(5, 11):
            z, x, y = [int(row[f'{c}{r}']) for c in 'nxy']
            require(prev <= z <= e, ('window count',m,r))
            prev = z
            if r not in maxima or maxima[r][0] < z:
                maxima[r] = (z, m, x, y)
        require(last == [z,x,y], 'length ten')
    require(not shapes, 'missing finite summaries')
    published = {int(t['length']):(int(t['N']),t['mask'],int(t['bx']),int(t['by']))
                 for t in table('maxima.csv') if t['group'] == '4x4'}
    require(maxima == published, 'published maxima')
    require(max(max(abs(x),abs(y)) for z,m,x,y in maxima.values()) == 92,
            'finite witnesses')
    return maxima


def ordinary():
    all_base = {}
    c = {}
    for row in table('radius.csv'):
        k, a, t, e, m, x, y = map(int,row.values())
        require(max(abs(x),abs(y)) == t, 'radius')
        if k == 1 and a != 220:
            require(a % 104 == 0, 'ordinary onset increment')
            p = a//104
            all_base[p] = max(all_base.get(p,0), e)
        if k == 1:
            c[a] = max(c.get(a,0), e - t*a//2)
    require(all_base == dict(enumerate((267238,180936,303350,248584,195472,174156),1)),
            'ordinary root bound')
    require(len(c) == 7 and max(c[a] + 883*a//2 for a in c) < 422508, 'onset gap')
    require(max(c)*10 < 6912 and 180588+6912*35 == 422508, 'onset progression')
    vals = {}
    for rec in table('cycles.csv'):
        if rec['group'] != '4x4':
            continue
        k,a,d,L,fw,bw,v,g,z = [int(x) for x in list(rec.values())[1:]]
        require(L == (fw+bw)*104*k + 116*v + 2752*g, 'cycle lengths')
        if (v,g) == (0,0):
            require(k == 1 and d == 0 and a%104 == 0 and 1 <= a//104 <= fw+bw <= 6, 'standard')
        elif (v,g) == (1,0):
            require((k,a,d,fw+bw) == (1,220,47,1), 'short')
        else:
            require((k,a,d,v,g,fw,bw) == (10,6912,1324,0,1,2,2), 'long')
        vals[v,g] = vals.get((v,g),0) + z
    require(vals == {(0,0):1832942, (1,0):17, (0,1):10}, 'branch types')
    return all_base


def middle_bounds():
    high = {}
    seen = set()
    for rec in table('peaks.csv'):
        k, tested, slow, r, n, m, x, y = map(int,rec.values())
        require(0 <= k < 3 and (tested,slow) ==
                ((983652,801),(136,11),(310,310))[k], 'screen coverage')
        require(5 <= r <= 21 and (k,r) not in seen, 'peak length')
        seen.add((k,r))
        high[r] = max(high.get(r,0),n)
    require(len(seen) == 51, 'peaks summary')
    return high


def verify(rows, maxima):
    roots = ordinary()
    high = middle_bounds()
    short = [a for a in table('exceptional-branches.csv') if int(a['k']) == 1]
    require(len(short) == 17 and max(SHORT5) == 976 and
            max(int(a['E']) for a in short) == 49799 and
            max(int(a['D']) for a in short) == 20978, 'short bounds')
    thresholds = []
    for r in range(5,11):
        P,m,x,y = maxima[r]
        i,g,v = rows[r]
        require(high[r] == P == (8630,34715,67408,109416,145469,173750)[r-5] and i < P,
                'finite maximum in Table 4')
        require((m,x,y) == (('0x0CA3',20,-5) if r==5 else ('0xB2F3',-92,-75)),
                'finite witness in Table 4')
        q = (P-i)//g+1
        require(i+(q-1)*g < P < i+q*g, ('strict threshold',r))
        require(2*(976 if r == 5 else 20978) + (R0+19)*v < 2*P, 'short through ten')
        require(g > 10*v and q <= Q0, 'short growth')
        thresholds.append(dict(r=r,finite=P,mask=m,anchor=[x,y],intercept=i,growth=g,
                               threshold=164+20*q,previous=i+(q-1)*g,first=i+q*g))
    require([z['threshold'] for z in thresholds] == [1644,1664,1544,1584,1584,1564],
            'sharp thresholds')
    require(maxima[6][0]-long_value(rows,Q0-1,6) == 1, 'last obstruction')
    require(long_value(rows,Q0,6) == 34964 and R0 == 1664, 'first common maximum')
    mid = []
    for r in range(11,22):
        l = long_value(rows,Q0,r)
        easy = 190000 + 9*624
        require(max(easy,high[r]) < l, ('middle lengths',r))
        mid.append(dict(r=r,screened=high[r],other_bound=easy,winner=l))
    require(long_value(rows,Q0,22) == 324017 > max(320197,max(roots.values())+6*(1456+103)),
            'lengths 22..103')
    require(long_value(rows,Q0,11) == 206038 > 49799+1456+58*(R0+19)+103 and
            rows[11][1] > 20*58, 'short 11..103')
    end = 1040*Q0+max(A)+1
    left,right = (long_value(rows,Q0,r) for r in (104,end))
    require(left == 359868 and right == 698988, 'long endpoints')
    require(left > 49799+110*(R0+19) and 2752 > 110*20, 'short r >= 104')
    gaps = []
    for p,e in sorted(roots.items()):
        upper = 320197 if p <= 4 else e
        first = left - (upper+p*(1456+104))
        last = right - (upper+p*(1456+end))
        require(min(first,last,6912-1040*p)>0, ('large r',p))
        gaps.append(dict(p=p,root_bound=upper,left_gap=first,right_gap=last,
                         right_gain=6912-1040*p))
    return dict(common_radius=R0,first_q=Q0,first_anchor=[-R0,29-R0],
                last_obstruction=dict(radius=R0-1,r=6,best=maxima[6][0],
                                      long=long_value(rows,Q0-1,6)),
                short_lengths=thresholds,intermediate=mid,endpoints=gaps,
                saturation_at_first_radius=end)


def evaluate(rows, maxima, R, r):
    q = (R-164)//20
    answer = dict(R=R,r=r)
    if R >= 864:
        answer['H'] = 180588+6912*q
    if r <= 10 and (q<0 or long_value(rows,q,r)<maxima[r][0]):
        z,m,x,y = maxima[r]
        answer.update(F=z,mask=m,anchor=[x,y])
    else:
        answer.update(F=long_value(rows,q,r),mask='0x4238',anchor=[-164-20*q,-135-20*q])
    if R>=R0:
        answer['first_saturating_length'] = 1040*q+7502
    return answer


def replays(rows,maxima):
    """Four direct runs. Test both sides of the last reversal without pumping."""
    from longlaw import measure, short_lookup
    lookup = short_lookup()
    selected = {}
    for r,(value,m,x,y) in maxima.items():
        selected.setdefault((m,x,y),{})[r] = value
    for j in (Q0-1,Q0):
        selected['0x4238',-164-20*j,-135-20*j] = {
            r:long_value(rows,j,r) for r in range(5,105)}
    for (m,x,y),target in selected.items():
        if m == '0x4238':
            q = (-x-164)//20
            E = 180588+6912*q
        else:
            from placement import trace as certify
            cells = {(x+i%4,y+i//4) for i in range(16) if int(m,16)>>i&1}
            E = certify(cells)[1]
        word,pos,ink = trace(int(m,16),x,y,E+104)
        require(word[E:] in W+W and word[E-1] != word[E+103], 'onset or phase')
        u,v,d = pos[E]
        dx,dy = pos[-1][0]-u,pos[-1][1]-v
        require(abs(dx) == abs(dy) == 2 and pos[-1][2] == d, 'drift')
        X = {(a,b) for a,b,_ in pos[E:-1]}
        old = set(ink)
        for a,b,_ in pos[E:-1]:
            old.symmetric_difference_update({(a,b)})
        diff = old ^ {(a-dx,b-dy) for a,b in ink}
        require(not any((a-u)%2 == 0 and (a-u)*dx >= 0 and (a-u)*dy == (b-v)*dx
                        for u,v in X for a,b in diff), 'future interference')
        matches,obs = measure(''.join(map(str,word)),lookup)
        for r,z in target.items():
            require(obs[r] == z, (m,x,y,r,z,obs[r]))
        if m == '0x4238':
            require(sorted(b-a for a,b in matches) == [1040*q+a for a in A], 'long runs')
        print(f'{m} ({x},{y}) E={E} N5={obs[5]} N6={obs[6]} N10={obs[10]}')
        del word,pos,ink,old,diff
    print('PASS. Finite witnesses and both sides of the threshold by direct replay.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',action='store_true', help='regenerate data/sharp.json')
    p.add_argument('--replay',action='store_true', help='also simulate four witnesses directly')
    p.add_argument('--at',nargs=2,type=int,metavar=('R','r'))
    args = p.parse_args()
    if args.at:
        R,r = args.at
        if r<5 or R<92 or (r>10 and R<R0):
            p.error('use R >= 1664 and r >= 5, or R >= 92 and 5 <= r <= 10')
    rows, maxima = law(), check_finite()
    summary = verify(rows,maxima)
    if args.replay:
        replays(rows,maxima)
    if args.save:
        OUT.write_text(json.dumps(summary,indent=2)+'\n',encoding='ascii',newline='\n')
    else:
        require(json.loads(OUT.read_text(encoding='ascii'))==summary, 'saved inequalities')
    print('PASS. Common threshold 1664. Last losing margin at 1663 is one at length 6.')
    if args.at:
        print(json.dumps(evaluate(rows,maxima,*args.at),indent=2))


if __name__ == '__main__':
    main()
