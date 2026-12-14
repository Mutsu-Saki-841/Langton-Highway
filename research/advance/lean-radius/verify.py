"""Verify Lean source receipts and dependency fingerprints, without rebuilding.

By default check all bundles. To inspect a newly rebuilt closure use
--mode NAME --record NEW.tsv --log NEW.log.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "extension"))
sys.path.insert(0, str(HERE / "corners"))
import corners_check
import count_check
import plateau_check
import extra_check
import full_check
import joint_check
import radius_check
import verify_record

BUNDLES = {
    "kernel": (radius_check, "kernel", HERE / "KERNEL"),
    "joint-kernel": (joint_check, "kernel", HERE / "JOINT-KERNEL"),
    "intervals": (joint_check, "intervals", HERE / "INTERVALS"),
    "radius": (radius_check, "all", HERE / "RADIUS"),
    "joint": (joint_check, "all", HERE / "JOINT"),
    "plateau": (plateau_check, "all", HERE / "plateau" / "PLATEAU"),
    "corners": (corners_check, "all", HERE / "corners" / "CORNERS"),
    "counts": (count_check, "all", HERE / "corners" / "COUNTS"),
    "union": (extra_check, "all", HERE / "extension" / "UNION"),
    "full": (full_check, "all", HERE / "FULL"),
}


def fingerprints(path: Path, required: list[str], groups, module) -> int:
    """Rebuild the local and inherited native-dependency sets from the rules."""
    expected = module.expected(groups)
    names = set()
    with path.open(encoding="utf-8") as fp:
        rows = csv.DictReader(fp, delimiter="\t")
        if rows.fieldnames != ["declaration","standard","exclusion_native",
                              "original_native","native_sha256"]:
            raise ValueError("Bad dependency header.")
        for term, row in zip(required, rows, strict=True):
            full = module.PRE + term
            calls = expected.get(term, set())
            old = {n for n in calls if not n.startswith(module.PRE)}
            digest = hashlib.sha256("\n".join(sorted(calls)).encode("utf8")).hexdigest()
            if (row["declaration"] != full or row["native_sha256"] != digest or
                    int(row["exclusion_native"]) != len(calls - old) or
                    int(row["original_native"]) != len(old)):
                raise ValueError("Unexpected native dependency summary for " + term)
            if row["standard"] and set(row["standard"].split(",")) - module.check.STANDARD:
                raise ValueError("Unexpected standard axiom for " + term)
            names.update(calls)
    return len(names)


def verify(mode: str, root=None, record=None, log=None) -> None:
    module, build, stem = BUNDLES[mode]
    status = record or stem.with_suffix(".tsv")
    hashes = stem.with_name(stem.name+"-AXIOMS.tsv")
    with tempfile.TemporaryDirectory(prefix="radius-verify-", dir=root) as temp:
        path = Path(temp).resolve()
        order, groups, required = module.generate(path, build)
        selected = {k:v for k,v in groups.items() if k in order and v}
        verify_record.receipts(status, path, order, selected)
        count = fingerprints(hashes, required, groups, module)
        print(mode, len(required), "dependency summaries,", count, "distinct native references.")
        if mode in ("kernel", "joint-kernel", "intervals") and count:
            raise ValueError("Compiler dependency in the kernel bundle.")
        if log:
            if log.suffix==".gz":
                with gzip.open(log,"rt",encoding="utf-8") as fp:report=fp.read()
            else:
                report = log.read_text(encoding="utf-8")
            summary = verify_record.dependencies(report, required, groups, module.audit)
            if summary != hashes.read_text(encoding="utf-8"):
                raise ValueError("The supplied dependency report differs from the release.")
            if "PASS  elapsed=" not in report:
                raise ValueError("Incomplete Lean log.")
            print("Axiom report agrees.", "Fresh replay confirmed." if
                "replaying ExAudit with --fresh" in report else "No fresh replay in log.")


def crosscheck() -> None:
    """Check the assembled bundle against each independently closed topic."""
    topics=("radius","joint","plateau","corners","counts","union")
    def table(mode,axioms):
        stem=BUNDLES[mode][2]
        path=stem.with_name(stem.name+("-AXIOMS" if axioms else "")+".tsv")
        with path.open(encoding="utf-8") as h:
            rows=csv.DictReader(h,delimiter="\t")
            if axioms:return {r["declaration"]:r for r in rows}
            return {r["module"]:r["sha256_lf"] for r in rows if r["module"]!="ExAudit"}
    for axioms in (False,True):
        whole=table("full",axioms)
        names=set()
        for mode in topics:
            part=table(mode,axioms)
            for k,v in part.items():
                if whole.get(k)!=v:raise ValueError("Bundle mismatch: "+mode+" "+k)
            names.update(part)
        if names!=set(whole):raise ValueError("Unexplained items in unified bundle.")
        print("Unified",len(names),"dependency summaries" if axioms else "sources",
              "agree with the six independent closures.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=[*BUNDLES, "all"], default="all")
    p.add_argument("--record", type=Path)
    p.add_argument("--log", type=Path)
    p.add_argument("--tmp-root", type=Path)
    args = p.parse_args()
    if args.mode == "all" and (args.record or args.log):
        p.error("Specify one bundle for --record or --log.")
    for mode in BUNDLES if args.mode == "all" else [args.mode]:
        log=HERE/"FULL-REPORT.txt.gz" if args.mode=="all" and mode=="full" else args.log
        verify(mode, args.tmp_root, args.record, log)
    if args.mode == "all":crosscheck()
    print("PASS. Source and dependency receipts checked. This did not run Lean.")


if __name__ == "__main__":
    main()
