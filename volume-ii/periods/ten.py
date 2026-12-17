"""Compare the two exact half-strip enumerations, including the height-9 overlap."""
from pathlib import Path
import argparse
import re
base=Path(__file__).resolve().parent


def read(path):
    return path.read_text(encoding='utf-8-sig').splitlines()


def need(test,*msg):
    if not test: raise ValueError(msg)


def reports(file,raw):
    result={}
    for l in read(file):
        if not l.startswith('height '):continue
        items=l.split()
        stats={k:int(v) for k,v in zip(items[::2],items[1::2],strict=True)}
        key=stats.pop('height'),stats.pop('phase')
        need(key not in result and key[1] in (0,1))
        if raw:
            need(0<stats.pop('live')<=1800001)
            stats['return-steps']=2*stats.pop('return-pairs')
        need(set(stats)=={'right','masks','merged','queries','columns','return-steps'})
        need(1<=stats['merged']<=stats['queries'] and stats['columns']<=16)
        result[key]=stats
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('first',type=Path,nargs='?',default=base/'axial_sets.txt')
    p.add_argument('second',type=Path,nargs='?',default=base/'ten_check.txt')
    args=p.parse_args()
    one=reports(args.first,True)
    two=reports(args.second,False)
    need(one==two and set(one)>={(10,0),(10,1)},'disagreement')
    old=read(base/'bands.txt')
    for h in (9,10):
        for ph in (0,1):
            d=one.get((h,ph))
            if not d:continue
            if h==9:
                line,=[s for s in old if s.startswith(f'axis a=9 phase={ph} ')]
                cols,masks=map(int,re.search(r"X=(\d+).*masks=(\d+)",line).groups())
                need((d['columns'],d['masks'])==(cols+1,masks),'height 9',ph)
            print(h,ph,*[d[k] for k in ['masks','right','queries','merged','columns','return-steps']])
    B=[one[10,p]['columns'] for p in (0,1)]
    need(B==[14,13])
    print('height 10 boards summed by phase',sum(one[10,p]['masks'] for p in (0,1)))
    print('B0 B1 factor',*B,sum(B)+1)
    print('Both reports agree. No enumeration in this Python check.')


if __name__=='__main__':main()
