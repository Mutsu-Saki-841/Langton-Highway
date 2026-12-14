"""Regression tests for the two-file decoder, including its CLI examples."""
from __future__ import annotations
import argparse
import csv
import subprocess
import sys
from pathlib import Path
from decode import Decoder,DEFAULT,HERE,need


EXAMPLES=[
    ('One placement from two window counts','8012 --n18 803420',0,
     'POINT mask=0x453A x=-15599 y=-15570 E=1724987'),
    ('The full half-ray at cost 8011','8011 --n18 255374',0,
     'RAY mask=0x8FB5 x0=-127 y0=-104 dx=-2 dy=-2 n>=0'),
    ('One absolute position from the onset and length six','8011 --n6 32002 --onset 303350',0,
     'POINT mask=0x8FB5 x=-143 y=-120 E=303350'),
    ('The same position using the longer count and the onset','8011 --n18 255374 --onset 303350',0,
     'POINT mask=0x8FB5 x=-143 y=-120 E=303350'),
    ('The last cost where the onset alone leaves two possibilities','6622 --onset 1361055',0,
     'POINT mask=0x9387 x=-21668 y=-21642 E=1361055\n'
     'POINT mask=0xE8C1 x=-12190 y=-12167 E=1361055'),
    ('Choosing one by its length-six count','6622 --n6 26625 --onset 1361055',0,
     'POINT mask=0x9387 x=-21668 y=-21642 E=1361055'),
    ('Choosing the other by its length-six count','6622 --n6 44747 --onset 1361055',0,
     'POINT mask=0xE8C1 x=-12190 y=-12167 E=1361055'),
    ('Four indistinguishable placements at the boundary','3795 --n18 122684',0,
     'POINT mask=0x4504 x=-63 y=-37 E=139812\n'
     'POINT mask=0x8A09 x=-64 y=-37 E=139812\n'
     'POINT mask=0x8A18 x=-64 y=-37 E=139812\n'
     'POINT mask=0x8A19 x=-64 y=-37 E=139812'),
    ('An impossible count','8012 --n18 0',1,'NO PREIMAGE'),
    ('An impossible onset on the indicated ray','8011 --n18 255374 --onset 303351',1,'NO PREIMAGE')]


def command(args):
    return subprocess.run([sys.executable,'-B',str(HERE/'decode.py'),*args.split()],
                          capture_output=True,text=True,check=False)


def examples(write):
    ticks=chr(96)*3
    text=['# Inverse decoder examples','',
          'Use Python 3.10 or newer. The only files needed are [decode.py](decode.py) and '
          '[data/decoder.csv.gz](data/decoder.csv.gz). Keep the data subdirectory next to '
          'the script, or pass the table location with '+chr(96)+'--table'+chr(96)+'. '
          'These commands are relative to the langton-three project root.','',
          'The first argument is the exact five-window cost, at least 3795. A ray contains '
          'all anchors $(x_0-2n,y_0-2n)$ for nonnegative integers $n$. Each point gives '
          'an absolute anchor and the earliest permanent onset. Empty inverse images return '
          'exit code 1. Malformed or out-of-scope input returns exit code 2. A valid nonempty '
          'answer returns exit code 0. All text blocks below give the complete standard output.','']
    for title,args,status,output in EXAMPLES:
        res=command(args)
        need((res.returncode,res.stdout,res.stderr)==(status,output+'\n',''),('CLI',args,res))
        text.extend(['## '+title,'',ticks+'sh','python -B advance/budget/decode.py '+args,
                     ticks,'',ticks+'text',output,ticks,''])
    bad=command('3794 --n18 100')
    need(bad.returncode==2 and not bad.stdout,'unproved cost')
    text.extend(['## Checks','',
                 'Run '+chr(96)+'python -B advance/budget/test_decode.py'+chr(96)+' to compare '
                 'these examples byte for byte, check all isolated high-cost points and '
                 'all ordinary roots, and test arbitrary-size translations. '
                 'The [inverse proof](HIGH.md) describes the supporting certificates.',''])
    raw='\n'.join(text).encode('ascii')
    target=HERE/'EXAMPLES.md'
    if write:target.write_bytes(raw)
    else:need(raw==target.read_bytes(),'example documentation')
    print('PASS. CLI examples:',len(EXAMPLES),'plus the out-of-scope test.')


def tests():
    api=Decoder()
    with (DEFAULT.parent/'lanes.csv').open(encoding='ascii',newline='') as f:
        ray={(int(z['N5']),int(z['N18'])):tuple(int(z[k]) for k in ('mask','x0','y0'))
             for z in csv.DictReader(f)}
    need(len(ray)==139,'lane count')
    N=10**5000
    checked=0
    def test(z,n):
        nonlocal checked
        b=z.b+z.step*n
        target=z.placed(n)
        m,x,y,e=target
        costs={r:z.score(r,n) for r in (6,18)}
        for query in (dict(n6=costs[6],onset=e),dict(n18=costs[18],onset=e)):
            answers=api.solve(b,**query)
            need(('POINT',*target) in answers,'point recovery')
            if b>=3796:need(len(answers)==1,'unexpected co-winner')
        answer=api.solve(b,n18=costs[18])
        if (b,costs[18]) in ray:
            a,u,v=ray[b,costs[18]]
            need(answer==[('RAY',a,u,v)] and m==a and u-x==v-y>=0 and (u-x)%2==0,
                 'ray membership')
        else:
            need(('POINT',*target) in answer and (b==3795 or len(answer)==1),'finite identity')
        checked+=1
    for group in api.fixed.values():
        for z in group:
            for n in ((0,1,9,10,N) if z.ordinary else (0,)):test(z,n)
    for z in api.growing:
        t=max(0,(3796-z.b+z.step-1)//z.step)
        for n in (t,t+1,N):test(z,n)
    big=command(str(N)+' --n18 '+str(102*N-13804))
    expected=f'POINT mask=0x453A x={425-2*N} y={454-2*N} E={220*N-37653}\n'
    need((big.returncode,big.stdout,big.stderr)==(0,expected,''),'5001-digit CLI')
    print('PASS. Round-tripped',checked,'placements plus a 5,001-digit CLI budget.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='refresh the checked example document')
    a=p.parse_args()
    examples(a.write)
    tests()
