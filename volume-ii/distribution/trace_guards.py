"""Trace the high-dimensional guard events in spaces/0000.

Requires GCC and the d2.bin produced by triples/all/plan.py. Run only on
your local trusted inputs. The source tree and evidence are read-only.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import subprocess
import sys

from guards import need, receipts


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--plans", type=Path, required=True)
    parser.add_argument("--cxx", default="g++")
    args = parser.parse_args()
    root = args.root.resolve()/"triples"
    replay = root/"replay"
    sys.path.insert(0, str(replay))
    import run

    need(Path(run.__file__).resolve() == replay/"run.py", "unexpected module")
    stops = receipts(root)
    expected = sorted([g, r, 800000, *v[:6]] for _, _, g, r, v in stops)
    table = run.loadtable(args.plans, 2)
    inputs = [defaultdict(list) for _ in run.cc.PARENTS]
    summary = run.cc.read_shard(root/"all", 4, 0, inputs)
    data = run.packet(4, 0, summary, inputs, 0, table)
    core = (replay/"surface/core.hpp").read_text(encoding="utf8")
    marker = "++total.stopped;"
    need(core.count(marker) == 1, "cannot locate counter")
    diagnostic = (
        "std::cerr << group << ' ' << root_number << ' ' << orbit.T;\n"
        "for (const auto& p:seeds) std::cerr << ' ' << (p.u+p.v)/2 << ' ' << (p.u-p.v)/2;\n"
        "std::cerr << std::endl;\n")
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/"replay"
        (folder/"surface").mkdir(parents=True)
        (folder/"surface/core.hpp").write_text(core.replace(marker, diagnostic+marker), encoding="utf8")
        unit = folder/"recheck.cpp"
        unit.write_bytes((replay/"recheck.cpp").read_bytes())
        exe = folder/"trace.exe"
        extra = ["-Wl,--stack,67108864"] if os.name == "nt" else []
        subprocess.run([args.cxx, "-O3", "-std=c++17", "-DHIGH_CHECK", "-I", str(replay),
                        *extra, str(unit), "-o", str(exe)], check=True)
        result = subprocess.run([str(exe)], input=data, capture_output=True, check=True)
    events = [list(map(int, row.split())) for row in result.stderr.splitlines()]
    need(sorted(events) == expected, events)
    recorded = (replay/"direct/spaces/0000.txt").read_bytes().replace(b"\r\n", b"\n")
    body = recorded.split(b"\n", 2)[2]
    need(result.stdout.replace(b"\r\n", b"\n") == body, "trace changed the receipt")
    for event in events:
        print("parent, root, stop, seeds:", *event)
    print("Original DIRECT ... OK body (LF) SHA-256", sha256(body).hexdigest())
    print("TRACE PASS. Both events match the two reason-1 transfers. Normal output unchanged.")


if __name__ == "__main__":
    main()
