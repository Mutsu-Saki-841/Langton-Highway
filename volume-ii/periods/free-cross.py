"""Exercise the streamed component closure on budgets where full storage fits.

This adds observation only. It records every non-empty group considered by
Plane::returned at its cheapest seen cost, BEFORE ancestor/cache checks.
The ordinary final-level branch and the specialized branch are each run with
and without caching. Their component maps are compared cell for cell with
the regular archive. A digest is printed for audit, never used for equality.
Run from the periods directory with a C++17 compiler, for example
    python -B free-cross.py g++ 9
Temporary source and executable are created inside this directory.
"""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def need(q, msg):
    if not q:
        raise RuntimeError(msg)


def inject(text):
    def once(old, new):
        nonlocal text
        need(text.count(old) == 1, "insertion site changed: " + old)
        text = text.replace(old, new)
    once("#include <algorithm>", "#include <algorithm>\n#include <map>")
    once("void Plane::returned(int k) {",
         "static map<Set,int> answers;\nvoid Plane::returned(int k) {")
    once("if(temp.empty())return;", """if(temp.empty())return;
    {
        Set sample=temp;
        sort(sample.begin(),sample.end());
        int origin=sample[0]&-int(2*X);
        for (int &u:sample) u-=origin;
        auto hit=answers.emplace(sample,k);
        if (!hit.second) hit.first->second=min(hit.first->second,k);
    }""")
    # Leave the normal output and all guard checks in place.
    pos = text.rfind("}")
    need(pos > text.find("int main(") > 0, "entry point changed")
    return text[:pos] + r"""
    for(auto &row:answers){
        printf("C %d",row.second);
        for(int u:row.first) printf(" %d",u);
        putchar('\n');
    }
""" + text[pos:]


def collect(exe, axis, k, path, archived):
    with path.open("wb") as raw:
        subprocess.run([exe, str(k), axis, "list"], check=True, stdout=raw)
    records = []
    plain = []
    observed = []
    xmax = tmax = 0
    with path.open("rb") as raw:
        for line in raw:
            if line.startswith(b"G "):
                plain.append(line[2:].rstrip())
            elif line.startswith(b"C "):
                observed.append(line[2:].rstrip())
            elif line.startswith(b"k="):
                stats = dict(re.findall(rb"(\w+)=(\d+)", line))
                records.append(int(stats[b"k"]))
                xmax = max(xmax, int(stats[b"x"]))
                tmax = max(tmax, int(stats[b"t"]))
    need(records[-1] == k, "level not completed")
    if archived:
        need(sorted(plain) == sorted(observed), "archive disagrees with return hooks")
    # Each line includes both the minimum cost and all the cells in order.
    block = b"\n".join(observed) + b"\n"
    return block, len(observed), xmax, tmax


def main(cxx, maximum):
    need(maximum in (8, 9), "choose 8 or 9")
    references = {}
    with tempfile.TemporaryDirectory(dir=".") as name:
        root = Path(name).resolve()
        src = root / "trial.cpp"
        exe = root / "trial.exe"
        raw = root / "out.txt"
        for flavor, library, cache in [
                ("free", 9, 0), ("free", 7, 0), ("free", 7, 14),
                ("free13", 7, 0), ("free13", 7, 14)]:
            original = Path(flavor + ".cpp").read_text(encoding="utf-8-sig")
            src.write_text(inject(original), encoding="utf-8")
            subprocess.run([cxx, "-O3", "-std=c++17", "-Wall", "-Wextra",
                            f"-DKEEP={library}", f"-DCACHE_LEVEL={cache}",
                            "-DRING_BITS=20", str(src), "-o", str(exe)], check=True)
            for k in range(8, maximum + 1):
                for axis in "HV":
                    row = collect(exe, axis, k, raw, library >= k)
                    data, n, x, t = row
                    ref = references.setdefault((k, axis), row)
                    need(data == ref[0], f"component mismatch {axis}:{k}")
                    print(flavor, "keep", library, "cache", cache, axis, k,
                          "groups", n, "x", x, "t", t, "sha256",
                          hashlib.sha256(data).hexdigest(), flush=True)
    print("All minimum-cost component tables agree cell by cell.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "g++",
         int(sys.argv[2]) if len(sys.argv) > 2 else 9)
