"""Rebuild and compare the feedback proofs. Python 3.10+, one C11 compiler.

    python -B check.py --cc gcc          # entire suite
    python -B check.py --quick --cc gcc  # sample only, omits the large jobs

All executable and object files are created in a new private directory under
this folder. No files in Langton-Highway or any network resources are used.
"""
from argparse import ArgumentParser
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from pristine import I, W, check
from verify import history, realise

HERE=Path(__file__).resolve().parent
LENGTHS=(4,12,15,21,38,74,85,109,119,143,145,173,179,206,209,224,242,
         257,260,278,293,308,314,329,344,359,365,380)


def output(argv,env):
    return subprocess.run(list(map(str,argv)),env=env,cwd=HERE,check=True,
                          text=True,encoding="utf-8",stdout=subprocess.PIPE).stdout


def compare(actual,name):
    text=(HERE/name).read_text(encoding="utf-8-sig")
    check(text.splitlines()==actual.splitlines(),"record mismatch",name)
    print("ok",name,flush=True)


def word_check(word,cap,all_phases=False):
    check(len(word)==LENGTHS[cap])
    w,previous,position,heading=realise(word)
    h=(W*2)[64:64+91]
    check(h not in word)
    nine={(W*2)[t:t+9] for t in range(104)}
    check(all(w[t:t+9] in nine for t in range(len(w)-8)))
    # Recompute all suffix costs from scratch, independently of both DFSs.
    for t in range(len(w)):
        first=len({position[k] for k in range(t,len(w)) if previous[k]<t and w[k]=="1"})
        check(first<=cap,t,first)
    if all_phases:
        v,prior,p,_=history(I,400)
        for i in range(104):
            indexes=[j for j in range(i,i+116) if prior[j]<i and v[j]=="1"]
            if len(indexes)+2>cap:
                check(v[i:1+max(indexes)] not in word)


def finite_languages(exe,env):
    rows=[]
    nodes=[]
    for m in range(27):
        r=output([exe["budget"],m,100000000,91],env)
        rows.append(r)
        line,word=r.splitlines()
        d=dict(v.split("=") for v in line.split())
        check(d["unresolved"]=="0" and int(d["max_length"])==LENGTHS[m])
        word_check(word.split("=")[1],m)
        nodes.append(int(d["nodes"]))
    compare("".join(rows[:24]),"budget-check.txt")
    compare("".join(rows[24:]),"extra-budgets.txt")
    for mode,file in [(1,"forward-64.txt"),(104,"forward-all.txt")]:
        r=output([exe["forward"],mode],env)
        compare(r,file)
        check(len(r.splitlines())==27)
        for m,line in enumerate(r.splitlines()):
            c,length,count,which,word=line.split()
            check(int(c)==m and int(length)==LENGTHS[m] and int(which)==mode)
            if mode==1:check(int(count)==nodes[m])
            word_check(word,m,mode==104)
    a=output([exe["budget"],27,120000000,91],env)
    b=output([exe["forward"],1,27],env)
    compare(a,"budget27-check.txt")
    compare(b,"forward27-check.txt")
    check("nodes=98327500 " in a and b.split()[2]=="98327500")
    word_check(a.splitlines()[1].split("=")[1],27)
    word_check(b.split()[4],27)
    print("ok forward/reverse counts and 83 independent witnesses",flush=True)


def run(folder,args):
    env=dict(os.environ,PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1",
             TMP=str(folder),TEMP=str(folder),TMPDIR=str(folder))
    names=["scattering","slabs","budget","forward","bounded","sieve27","priced","folds"]
    exe={}
    for name in names:
        exe[name]=folder/(name+(".exe" if os.name=="nt" else ""))
        output([args.cc,"-O3","-std=c11","-Wall","-Wextra",HERE/(name+".c"),
                "-o",exe[name]],env)

    def python(name,*argv):
        return output([sys.executable,"-B",HERE/(name+".py"),*argv],env)

    verify=python("verify")
    check(verify.strip().endswith("All finite checks passed."))
    print(verify.strip(),flush=True)
    compare(python("isolation"),"isolation-check.txt")
    compare(python("pulse"),"pulse-check.txt")
    compare(python("pristine"),"pristine-check.txt")
    compare(python("phase_profiles",exe["scattering"]),"phase-check.txt")
    compare(python("near"),"near-check.txt")
    compare(python("twentyfive",exe["scattering"]),"twentyfive-check.txt")
    compare(python("geometry",exe["scattering"]),"geometry-check.txt")
    finite_languages(exe,env)
    compare(python("twoimport"),"twoimport-check.txt")
    compare(python("sample27",exe["sieve27"],exe["scattering"]),"sample27-check.txt")
    compare(python("chains"),"chains-check.txt")
    compare(python("connections28",exe["priced"],exe["scattering"]),"connections28-check.txt")
    compare(python("slabs",exe["slabs"]),"slabs-check.txt")
    compare(python("verify_pumps",exe["slabs"]),"regression-check.txt")
    if args.quick:
        print("SAMPLE ONLY. Skipped two_more.py, bounded.py, connections29.py, connections30.py and transfer30.py.")
    else:
        compare(python("two_more",exe["slabs"]),"two-more-check.txt")
        compare(python("bounded",exe["bounded"],exe["slabs"]),"bounded-check.txt")
        compare(python("connections29",exe["priced"],exe["scattering"]),"connections29-check.txt")
        compare(python("connections30",exe["folds"]),"connections30-check.txt")
        compare(python("transfer30",exe["folds"]),"transfer30-check.txt")
        print("All stored records matched.")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--quick",action="store_true")
    parser.add_argument("--cc",default=os.environ.get("CC") or shutil.which("gcc") or shutil.which("cc"))
    args=parser.parse_args()
    if not args.cc:parser.error("provide --cc with the path to a GCC-compatible C11 compiler")
    with TemporaryDirectory(prefix="proof-check-",dir=HERE) as folder:
        path=Path(folder).resolve()
        check(path.parent==HERE and path.name.startswith("proof-check-"))
        run(path,args)
