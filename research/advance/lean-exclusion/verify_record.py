"""Check the source receipts and the transcribed numerical table.

This is a quick consistency test, not a Lean build. See check.py for
actual recompilation. --record and --log can point to a fresh --mode all run.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
import hashlib
from pathlib import Path
import re
import tempfile

import check
import snapshots

HERE = Path(__file__).resolve().parent


def table():
    report = (HERE / "ExReport.lean").read_text(encoding="utf-8")
    report = report.split("def reports :", 1)[1].split("def shortReport", 1)[0]
    fields = re.findall(r"⟨(0x[A-F0-9]+),(\d+),(\(-\d+,-\d+\)),"
                        r"(\d+),(\d+),(\d+),(\d+)⟩", report)
    expected = [[str(i) if i < 17 else "D", *row] for i, row in enumerate(fields)]
    proof = (HERE / "PROOF.md").read_text(encoding="utf-8")
    observed = [[v.strip().strip("`") for v in line.split("|")[1:-1]]
                for line in proof.splitlines() if line.startswith("| ") and "`0x" in line]
    if len(expected) != 18 or observed != expected:
        raise ValueError("The table in PROOF.md differs from the checked Lean values.")
    standard = (check.FORMAL / "Standard.lean").read_text(encoding="utf-8")
    word = "".join(re.findall("[01]", standard.split("def word :", 1)[1].split(
        "[", 1)[1].split("]", 1)[0]))
    if len(word) != 104 or f"\n{word}\n" not in proof:
        raise ValueError("The reference word in PROOF.md differs from Standard.lean.")
    snapshots.white()
    if snapshots.seven() != (HERE / "ExBandCheck.lean").read_text(encoding="utf-8"):
        raise ValueError("The seven-cell checkpoint log differs from the replay.")


def receipts(path: Path, work: Path, order, groups):
    expected = set(order) | {"ExAudit"}
    data = {}
    with path.open(encoding="utf-8", newline="") as inp:
        rows = csv.DictReader(inp, delimiter="\t")
        if rows.fieldnames != ["module", "seconds", "exit", "sha256_lf"]:
            raise ValueError("Unexpected timing table columns.")
        for row in rows:
            name = row["module"]
            if row["exit"] != "0":
                raise ValueError("Failed compilation for " + name)
            if name in {"version", "link", "replay"}:
                continue
            if name in data or name not in expected:
                raise ValueError("Duplicate or unknown module " + name)
            source = work / (name + ".lean")
            if row["sha256_lf"] != check.sha(source):
                raise ValueError("Source digest mismatch for " + name)
            seconds = Decimal(row["seconds"])
            if not seconds.is_finite() or seconds < 0:
                raise ValueError("Bad time for " + name)
            data[name] = seconds
    if set(data) != expected:
        raise ValueError(f"Missing modules {sorted(expected - set(data))}")
    for key, names in groups.items():
        print(key, len(names), "batches,", sum(data[n] for n in names), "process-seconds")
    print(len(expected), "Lean source digests matched, including ExAudit.")


def dependencies(output: str, required, groups, validator=check.audit):
    validator(output, required, groups)
    items = {}
    for m in re.finditer(r"'([^'\n]+)' (?:depends on axioms: \[(.*?)\]|"
                         r"does not depend on any axioms)", output, re.S):
        decl, names = m.groups()
        axioms = {a.strip() for a in (names or "").split(",") if a.strip()}
        native = axioms - check.STANDARD
        local = {a for a in native if a.startswith("Langton.Exclusion.")}
        digest = hashlib.sha256("\n".join(sorted(native)).encode("utf-8")).hexdigest()
        items[decl] = "\t".join([decl, ",".join(sorted(axioms & check.STANDARD)),
                                 str(len(local)), str(len(native - local)), digest])
    header = "declaration\tstandard\texclusion_native\toriginal_native\tnative_sha256"
    return "\n".join([header, *(items["Langton.Exclusion." + k] for k in required)]) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record", type=Path, default=HERE / "RECORD.tsv")
    p.add_argument("--log", type=Path, help="compare a --mode all --log report")
    p.add_argument("--kernel-record", type=Path, default=HERE / "KERNEL.tsv")
    p.add_argument("--kernel-log", type=Path, help="also inspect a --mode kernel --log report")
    p.add_argument("--tmp-root", type=Path)
    opt = p.parse_args()
    table()
    with tempfile.TemporaryDirectory(prefix="check-receipts-", dir=opt.tmp_root) as tmp:
        work = Path(tmp).resolve()
        order, groups, required = check.generate(work, "all")
        receipts(opt.record, work, order, groups)
        if opt.log:
            text = dependencies(opt.log.read_text(encoding="utf-8"), required, groups)
            if text != (HERE / "AXIOMS.tsv").read_text(encoding="utf-8"):
                raise ValueError("Recorded axiom dependencies differ from the supplied log.")
            print(len(required), "declaration dependencies agreed.")
    with tempfile.TemporaryDirectory(prefix="check-core-", dir=opt.tmp_root) as tmp:
        work = Path(tmp).resolve()
        order, groups, required = check.generate(work, "kernel")
        receipts(opt.kernel_record, work, order, {})
        if opt.kernel_log:
            log = opt.kernel_log.read_text(encoding="utf-8")
            if check.audit(log, required, groups):
                raise ValueError("The pure kernel report includes a computation dependency.")
            print(len(required), "kernel declarations were free of native computation dependencies.")
    print("PASS  Receipt and transcription check. No Lean proof was run.")


if __name__ == "__main__":
    main()
