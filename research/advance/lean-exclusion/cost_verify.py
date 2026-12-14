"""Compare the supplementary Lean receipts and the isolated-position table.

No arithmetic shards are executed here. Run cost_check.py to recompile.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import tempfile

import cost_check
import cost_spotcheck
import verify_record

HERE = Path(__file__).resolve().parent


def table():
    kernel = (HERE / "ExCostKernel.lean").read_text(encoding="utf-8")
    ticks = (HERE / "ExCostTicks.lean").read_text(encoding="utf-8")
    section = kernel.split("def hot :", 1)[1].split("def square", 1)[0]
    square = re.findall(r"\(translates \(decoded (0x[A-F0-9]+)\) "
                        r"\((-?\d+),(-?\d+)\),(\d+),(\d+)\)", section)
    thin, = re.findall(r"\(translates narrowD9 \((-?\d+),(-?\d+)\),(\d+),(\d+)\)", section)
    width, mask = re.search(r"def narrowD9[^\n]*\n  \(grid (\d+) 1\).*?"
                            r"\((0x[A-F0-9]+) : Nat\)", kernel).groups()
    data = [(4, *s) for s in square] + [(int(width), mask, *thin)]
    times = re.findall(r"\((\d+),(\d+)\)", ticks.split("hot.zip [", 1)[1].split("]", 1)[0])
    rows = [(w, int(m, 16), (int(x), int(y)), int(e), int(p), int(f), int(g))
            for (w, m, x, y, f, g), (e, p) in zip(data, times, strict=True)]
    if rows != cost_spotcheck.table():
        raise ValueError("COST.md table does not match the Lean positions or times.")


def check_mode(mode, record, log, tmp_root=None):
    with tempfile.TemporaryDirectory(prefix="cost-records-", dir=tmp_root) as tmp:
        work = Path(tmp).resolve()
        order, groups, required = cost_check.generate(work, mode)
        verify_record.receipts(record, work, order, groups if mode == "all" else {})
        if log:
            text = verify_record.dependencies(log.read_text(encoding="utf-8"), required,
                                              groups, cost_check.audit)
            if mode == "all" and text != (HERE / "COST-AXIOMS.tsv").read_text(encoding="utf-8"):
                raise ValueError("The cost dependency report differs from COST-AXIOMS.tsv.")
            print(mode, len(required), "axiom reports checked.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, default=HERE / "COST-RECORD.tsv")
    parser.add_argument("--kernel-record", type=Path, default=HERE / "COST-KERNEL.tsv")
    parser.add_argument("--log", type=Path)
    parser.add_argument("--kernel-log", type=Path)
    parser.add_argument("--tmp-root", type=Path)
    o = parser.parse_args()
    table()
    check_mode("all", o.record, o.log, o.tmp_root)
    check_mode("kernel", o.kernel_record, o.kernel_log, o.tmp_root)
    print("PASS: supplementary source digests, table and any supplied logs.")


if __name__ == "__main__":
    main()
