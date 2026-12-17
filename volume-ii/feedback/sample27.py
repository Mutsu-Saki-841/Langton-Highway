"""Compare suffix-snapshot fourth insertions with complete fresh C walks."""
from pathlib import Path
import subprocess
import sys
from near import BASE,check
from pristine import clean_tail
from verify import history


def run(sieve,replay):
    output=subprocess.run([str(Path(sieve).resolve()),"4","samples"],
                          text=True,stdout=subprocess.PIPE,check=True)
    rows=[]
    lines=[]
    results=[]
    for line in output.stdout.splitlines():
        if line.startswith("sample "):
            mark,bound,n,cap,*coordinates=line.split()
            check(n==cap=="26" and len(coordinates)==52)
            seed=set(zip(map(int,coordinates[::2]),map(int,coordinates[1::2])))
            check(len(seed)==26 and BASE<=seed)
            lines.append(f"{len(rows)} {n} "+" ".join(coordinates)+"\n")
            rows.append(int(bound))
        else:
            results.append(line)
    expected=Path(__file__).with_name("sieve27-check.txt").read_text(encoding="utf-8-sig").splitlines()
    check(results==expected)
    check(len(rows)==(3582879-1)//1009+1)
    out=subprocess.run([str(Path(replay).resolve()),"26"],input="".join(lines),
                       text=True,stdout=subprocess.PIPE,check=True)
    replayed=[tuple(map(int,s.split())) for s in out.stdout.splitlines()]
    mismatch=[(i,rows[i],end) for i,end in replayed if rows[i]!=end]
    print("different raw end times",len(mismatch),mismatch[:10])
    check(len(replayed)==len(rows) and all(i==j for i,(j,e) in enumerate(replayed)))
    check(mismatch==[(1295,5877,5773)],"independent replay")
    for i,t,e in mismatch:
        values=list(map(int,lines[i].split()[2:]))
        seed=set(zip(values[::2],values[1::2]))
        w,prev,p,h=history(seed,t)
        first=[j for j in range(t) if prev[j]<0 and w[j]=='1']
        check(len(first)==26 and e<first[-1]<t)
        for a in (e,t):
            board=seed.copy()
            for pt in p[:a]:board.symmetric_difference_update([pt])
            check(clean_tail(board,p[a],h[a]))
        print("independent Python check of both rays, fourth insertion at",first[-1])
    print("All summary records matched")
    print("sampled fourth insertions, passes, total full prefix steps",
          len(rows),sum(t>0 for t in rows),sum(abs(t) for t in rows))


if __name__=="__main__":
    run(*sys.argv[1:])
