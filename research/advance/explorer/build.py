"""Build the standalone Chinese Langton lab from the published census tables.

Python 3.10+, standard library. No web requests or package installation.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ADVANCE = HERE.parent
DATA = ADVANCE / "global" / "data"
sys.path.insert(0, str(ADVANCE / "entry"))
import entry


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_rows(path, skip=False):
    with path.open("r", encoding="ascii", newline="") as f:
        reader = csv.reader(f)
        if skip:
            next(reader)
        for row in reader:
            values = list(map(int, row))
            require(all(abs(x) <= 2**53-1 for x in values), "JSON integer is not safe")
            yield values


def ordered(table):
    return bool(table) and all(a[0] < b[0] for a, b in zip(table, table[1:]))


def collect():
    low, short = [], [[] for _ in range(14)]
    for f, *key in read_rows(DATA / "low.csv", True):
        require(f == len(low) and len(key) == 4, "low table")
        low.append(key)
    require(len(low) == 225, "low coverage")
    for f, r, v, *key in read_rows(DATA / "short.csv", True):
        require(6 <= r <= 19 and len(key) == 4, "short table")
        short[r-6].append([f, v, *key])
    require(all(ordered(t) and t[0][0] == 0 for t in short), "short coverage")
    profiles = []
    for uid, *row in read_rows(DATA / "profiles.csv"):
        require(uid == len(profiles) and len(row) % 2 == 1 and len(row) >= 7,
                "profile ordering")
        profiles.append(row)
    index = list(read_rows(DATA / "index.csv"))
    require(ordered(index) and index[0][0] == 0, "budget levels")
    for f, *segments in index:
        require(len(segments) % 2 == 0 and segments[0] == 20, "segment coverage")
        anchors = segments[::2]
        require(all(a < b for a, b in zip(anchors, anchors[1:])), "segment ordering")
        require(all(0 <= k < len(profiles) and profiles[k][0] <= f
                    for k in segments[1::2]), "profile reference")
    coef = {}
    for r, d, _, _, c, *_ in read_rows(ADVANCE / "strips" / "budget-coefficients.csv", True):
        if r < 104:
            coef[r] = [d, c]
    require(set(coef) == set(range(6, 104)), "short formula coefficients")
    require(len(entry.W) == 104 and len(entry.R) == 24 and len(entry.B) == 11, "word lengths")
    return dict(W=entry.W, R=entry.R, C=entry.B, low=low, short=short,
                profiles=profiles, index=index, coef=coef)


def build():
    doc = (HERE / "page.html").read_text(encoding="utf-8")
    obj = collect()
    data = json.dumps(obj, ensure_ascii=True, separators=(",", ":"))
    require("<" not in data, "unsafe JSON")
    fingerprint = hashlib.sha256(data.encode("ascii")).hexdigest()
    replace = {
        "DATA": data,
        "DIGEST": fingerprint,
        "STYLE": (HERE / "style.css").read_text(encoding="utf-8").strip(),
        "LOGIC": (HERE / "logic.js").read_text(encoding="utf-8").strip(),
        "UI": (HERE / "interface.js").read_text(encoding="utf-8").strip(),
    }
    for name, body in replace.items():
        marker = "@@"+name+"@@"
        require(doc.count(marker) == 1, "bad template location: "+marker)
        doc = doc.replace(marker, body)
    require("@@" not in doc, "unexpanded template")
    require(not any(token in doc.lower() for token in ("<script src", "@import", "fetch(",
            "xmlhttprequest", "websocket(", "<iframe", "<link rel=\"stylesheet\"")), "external resource")
    return doc.replace("\r\n", "\n").encode("utf-8"), fingerprint


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true", help="Only compare with the distributed HTML")
    args = p.parse_args()
    html, key = build()
    out = HERE / "langton-lab.html"
    if args.check:
        require(out.read_bytes() == html, "HTML is out of date")
    else:
        out.write_bytes(html)
    print("langton-lab.html", len(html), "bytes")
    print("Embedded data SHA-256", key)
    print("HTML SHA-256", hashlib.sha256(html).hexdigest())
