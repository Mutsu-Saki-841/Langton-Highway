"""Compare a fresh full Cartesian replay with the saved per-shard results.

The three-cell proof bundle excludes this later calculation. The source
and both sets of logs stay read-only. An optional --save writes a new file.
Use from the full volume II tree. Without arguments compare the two
archived sets of receipts. For a fresh run pass --logs and --exe together.
"""
import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/"triples/peaks/cartcheck"
FAMILIES = [("near", 1024), ("outer", 768), ("inner", 768), ("planes", 1024), ("spaces", 46)]


def need(ok, *where):
    if not ok:
        raise ValueError(where)


def canonical(item):
    return json.dumps(item, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def attach(h, label, data):
    name = label.encode("ascii")
    h.update(len(name).to_bytes(4, "little")+name+len(data).to_bytes(8, "little")+data)


def compare(folder, exe, save):
    old = BASE/"logs"
    need((folder is None) == (exe is None), "pass both --logs and --exe")
    if folder is None:
        need(save is None, "use --save only for fresh log comparisons")
        audit = ROOT/"output/audit"
        saved = json.loads((audit/"cartesian-records.json").read_bytes())
        report = (audit/"cartesian-run.txt").read_text(encoding="ascii")
        binary, recorded = re.findall(
            r" binary ([a-f0-9]{64})\nrange 0 3630 shards 3630 digest ([a-f0-9]{64})\n", report)[0]
        need(isinstance(saved, list) and len(saved) == 3630, "missing saved rows")
    else:
        need(old.resolve() != folder.resolve() and exe.is_file(), "supply fresh logs and executable")
        binary = sha256(exe.read_bytes()).hexdigest()
        saved = []
    source, inventory, counts, ok = (BASE/"full.txt").read_text(encoding="ascii").splitlines()
    need(ok == "FULL CARTESIAN REPLAY VERIFIED", "summary")
    version = source.split()[1]
    expected = ast.literal_eval(counts.split(" totals ", 1)[1])
    binaries = (source.split()[-1], binary)
    for which, binary in zip(["original", "new"], binaries):
        print(which, "executable SHA-256", binary)
    named = set()
    totals = Counter()
    hashes = (sha256(), sha256())
    common = sha256()
    for family, n in FAMILIES:
        group = Counter()
        for j in range(n):
            i = len(named)
            label = f"{family}-{j:04d}"
            name = f"{i:04d}-{label}.json"
            named.add(name)
            rows = []
            for home, identity, h in zip([old, folder], binaries, hashes, strict=True):
                if home is not None:
                    p = home/name
                    row = json.loads(p.read_bytes())
                    if home == folder:
                        saved.append(row.copy())
                else:
                    p = f"saved row {i}"
                    row = saved[i].copy()
                checksum = row.pop("sha256")
                need(checksum == sha256(canonical(row)).hexdigest(), p, "digest")
                attach(h, label, bytes.fromhex(checksum))
                need(row.pop("exe") == identity, p, "wrong executable")
                need(row["source"] == version and row["index"] == i and row["shard"] == label
                     and row["version"] == "cartcheck-v1", p, "wrong labels or source")
                rows.append(row)
            # Compare all other fields exactly, including the input packet digest.
            need(canonical(rows[0]) == canonical(rows[1]), name, "shard differs")
            attach(common, label, canonical(rows[0]))
            values = rows[0]["verified"]
            need(values.keys() == expected.keys(), name)
            for key, value in values.items():
                need(type(value) is int and value >= 0, name, key)
                for acc in [group, totals]:
                    acc[key] = max(acc[key], value) if key.startswith("max") else acc[key]+value
        print(family, n, "bases", group["P"], "units", group["active"], "steps", group["steps"])
    for home in [old, folder]:
        if home is not None:
            need({p.name for p in home.glob("*.json")} == named, home, "unexpected shard")
    need(len(named) == 3630 and totals == expected and totals["P"]+totals["active"] == 1594958,
         "counts", dict(totals))
    need(hashes[0].hexdigest() == inventory.split()[-1], "archive digest")
    if folder is None:
        need(hashes[1].hexdigest() == recorded, "saved second run inventory")
    if save is not None:
        with save.open("xb") as f:
            f.write(b"[\n"+b",\n".join(map(canonical, saved))+b"\n]\n")
    print("Old inventory", hashes[0].hexdigest())
    print("New inventory", hashes[1].hexdigest())
    print("Shared fields (excluding exe and self-digest)", common.hexdigest())
    print("Totals", dict(totals))
    print("CARTESIAN COMPARISON PASS. 3630 matched pairs. Every input digest, source and counter agrees.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--logs", type=Path)
    p.add_argument("--exe", type=Path)
    p.add_argument("--save", type=Path, help="preserve the second set of receipts, in order")
    args = p.parse_args()
    compare(args.logs, args.exe, args.save)
