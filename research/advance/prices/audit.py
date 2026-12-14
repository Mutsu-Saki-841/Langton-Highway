"""Check finite projections, exact inverse and comparisons from the recorded runs."""
from collections import Counter,defaultdict
import argparse,csv,gzip
from pathlib import Path
from exact import basic,least,confirm,solve,records,score
from three import ROOT,check,seed,onset,prove,table
from zero import prove as first_case

def compressed(name):
    return gzip.decompress((ROOT/(name+'.gz')).read_bytes()).decode('ascii').splitlines()

def get(name):
    return [list(map(int,line.split()))for line in compressed(name)]

def projection(work=None):
    lines=compressed('price-bins.txt')
    if work:
        for f in ('price-bins.txt','envelope.txt','margin.txt'):
            check((work/f).read_text(encoding='ascii').splitlines()==compressed(f),f)
        c=Counter((work/'anew.txt').read_text(encoding='ascii').splitlines())
        check(c==Counter((ROOT/'../pair/census.txt').read_text(encoding='ascii').splitlines()),"chart rebuild")
        r=(work/'recount.txt').read_text(encoding='ascii').splitlines()
        check(len(r)==len(lines)-1)
        check(all(y.split()==x.split()[:6]for x,y in zip(lines[1:],r)),"distinct replay")
        print('Compared both independent chart projections and parent census')
    seen=set();samples=defaultdict(list)
    for row in lines[1:]:
        m,r,b,p,a,q,e,x,y,z,w=map(int,row.split())
        check((m,r,b)not in seen and 1<=m<=2 and 5<=r<=10 and min(b,p,a,q)>=0 and p+a+q>0)
        seen.add((m,r,b))
        samples[r,m].append((b,p,a,q))
    for r in range(5,11):
        for m in (1,2):
            v=samples[r,m]
            check([sum(x[j]for x in v)for j in range(1,4)]==
                ([2036,22,0]if m==1 else [2274567,82675,506]))
            check(v==sorted(v))
            print('mass',m,'length',r,'values',len(v),'first last',v[0][0],v[-1][0])
    n=records()
    check(set(n[1])<=set(n[2]))
    check(len(n[1])==569 and len(n[2])==4164)
    check(max(n[1])==2850 and max(n[2])==7501 and min(n[2])==1)
    check(199 in n[1] and set(range(1,2951))<=set(n[2]) and 2951 not in n[2])
    check(n[2][1]==[1,0,0,276,0,1,1,1])
    check(Counter(least(i)for i in range(7502))=={0:1,1:568,2:3595,3:3338})
    for b in range(7503):
        pts,e=basic(b)
        check(len(pts)==least(b))
        if len(pts)==3 and b:check(score('A',b,5)==b)
    check(least(10**100)==3)
    print('Minimum-mass histogram on 0..7501:',[sum(least(b)==m for b in range(7502))for m in range(4)])
    return n

def compare(n):
    envelope={b:x for b,*x in get('envelope.txt')}
    D={(b,j):x for b,j,*x in get('margin.txt')}
    check(set(envelope)==set(n[2]))
    check(set(D)=={(b,j)for b in n[2]if b>=225 for j in range(2)})
    for b,v in envelope.items():
        check(len(v)==30)
        if b>=225:
            for i,name in enumerate('XA'):
                check(D[b,i][0]<=min(v[2+r-6]-score(name,b,r)for r in range(6,20)))
    for j in range(2):
        print('Best worst-length margins vs','XA'[j],'at 225..239')
        print(*[D[b,j][0]for b in range(225,240)])
        tail=max((v[0],b,v[1])for (b,i),v in D.items()if i==j and b>=240)
        print('Best thereafter, price, length',*tail)
        check(tail==[(-209,245,25),(-541,245,25)][j])
    check({b for (b,j),v in D.items() if j==0 and v[0]>0}==set(range(225,240)))
    check({b for (b,j),v in D.items() if j==1 and v[0]>0}==set(range(225,234))|{235})
    check({b for (b,j),v in D.items() if j==1 and not v[0]}=={237})
    # A certificate for the opposite universal quantifier.
    # From price 1774 the stationary cases are below A even when the
    # upper bounds at 6..19 are taken over *all* chart dimensions.
    a=[min((score('A',b,r)-v[r-4],b)for b,v in envelope.items()if b>=1774)for r in range(6,20)]
    last=min((score('A',b,20)-v[1],b)for b,v in envelope.items()if b>=1774)
    check(min(a)==(4261,1810) and last==(83755,1775))
    print('Minimum A advantage at 6..19',a,'and 20 vs stationary E',last)
    rays={b for b,v in n[2].items() if v[1]+v[2]}
    check({b for b,v in n[1].items()if v[1]+v[2]}<=rays)
    check(len(rays)==2633 and min(rays)==2 and max(rays)==6733)
    check(min(set(range(225,1776))-rays)==1774)
    print('Two-cell moving costs',len(rays),'with',len([b for b,v in n[2].items()if v[2]]),'quadrant costs')
    f=ROOT/'../extension/data/fibres.csv'
    U={int(x['N5'])for x in csv.DictReader(f.read_text(encoding='ascii').splitlines())if int(x['ordinary'])}
    high=U|{b for b in rays if b>=199}
    check(len(U)==3244 and len(high)==3331 and max(high)==8011 and min(set(range(199,8013))-high)==2464)
    print('Union plus unrestricted pairs, b>=199, infinite',len(high),'first finite 2464, last infinite',max(high))

def smoke():
    for b in (0,1,2,3,6,199,203,225,231,234,239,2950):
        pts,e=solve(b);confirm(b,pts,e)
    for b in (0,1):
        pts,e=solve(b,5);check(confirm(b,pts,e)==93)
    for b in (2951,7502,10**100):
        pts,e=solve(b,4)
        check(len(pts)==4 and pts[-1]==(-17-2*(onset('A',b)+100),26+2*(onset('A',b)+100)))
    print('Replayed examples and checked large-integer placement')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path,nargs='?',help='folder with outputs from the two instrumented C++ sources')
    a=p.parse_args()
    compare(projection(a.work))
    smoke()
    print('PASS')
