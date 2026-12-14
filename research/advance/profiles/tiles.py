"""A two-letter family with an explicit all-length profile.
P W^j P ... may have adjacent P. A final P is followed by W forever.
"""
from ports import W,need,trace,replay,product,factors
from realize import certify
from pathlib import Path
import argparse

P=W[:14]

def weighted(gaps):
    need(gaps and all(x>=0 for x in gaps))
    return [104*j+14-7*(i==0)for i,j in enumerate(gaps)]


def count(gaps,r):
    need(r>=1)
    return sum(min(t,max(0,r-8))for t in weighted(gaps))


def mass(gaps):
    return 13+sum(11 if j else 7 if i and gaps[i-1]else 5 for i,j in enumerate(gaps))


def delta(word):
    """Change in first black reads on appending P before a standard tail."""
    return len(replay(word+P+W*4)[1])-len(replay(word+W*4)[1])


def check():
    for u in W,P:
        p,_,_=replay(u)
        need(p==(4,0 if u==W else 2,1))
        need(all(0<=x<=10 for (x,d,h),b in trace(u)))
    for L in range(3):
        for a in product([W,P],repeat=L):
            word=''.join(a)
            d=delta(word)
            want=11 if a and a[-1]==W else 7 if a==(W,P)else 5
            need(d==want)
            print('history',''.join('W'if x==W else 'P'for x in a)or '-',d)
    # An r-block of up to 21 bits meets at most three consecutive tiles.
    # The first two transitions and their histories occur in the table.
    for a in product([W,P],repeat=3):
        text=''.join(a)
        replay(text)
        stops=[sum(map(len,a[:i+1]))for i,u in enumerate(a)if u==P]
        for r in range(1,22):
            bad=[j for j in range(len(text)-r+1)if text[j:j+r]not in factors(W,r)]
            need(bad==[j for j in range(len(text)-r+1)if any(t-r<j<t-7 for t in stops)])
    for a in ((0,),(1,),(0,0),(1,0,0,1),(1,2,0,3),(1,3,0,2),(3,0,0,0,0,1,1,2)):
        word=''.join(W*i+P for i in a)
        e=len(word)-7
        need(e==sum(weighted(a)))
        need(len(certify(word,e,8))==mass(a))
        for r in (9,14,21,22,27,99,122,130,207,412):
            obs=word+W*5
            ref=W*6
            need(sum(obs[i:i+r]not in ref for i in range(e))==count(a,r))
    print('PASS')


def make(gaps,out=None):
    w=''.join(W*i+P for i in gaps)
    e=len(w)-7
    cells=certify(w,e,8)
    need(len(cells)==mass(gaps))
    if out:out.write_text(''.join(f'{x} {y}\n'for x,y in sorted(cells)),encoding='ascii',newline='\n')
    print('black cells',len(cells),'E',e,'weights',*weighted(gaps))
    print('counts at 8,9,14,21,22,100,300',*[count(gaps,r)for r in (8,9,14,21,22,100,300)])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('gaps',type=int,nargs='*')
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    if a.gaps:make(a.gaps,a.save)
    else:check()
