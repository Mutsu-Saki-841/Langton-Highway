"""Check the source and dependency receipts of the observation appendix."""
import argparse
from pathlib import Path
import tempfile

import observer_check
import verify_record

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record", type=Path, default=HERE/"OBS-RECORD.tsv")
    p.add_argument("--kernel-record", type=Path, default=HERE/"OBS-KERNEL.tsv")
    p.add_argument("--log", type=Path, help="output from --mode sample --log")
    p.add_argument("--kernel-log", type=Path, help="output from --mode kernel --log")
    p.add_argument("--tmp-root", type=Path)
    o = p.parse_args()
    expected = (HERE/"OBS-AXIOMS.tsv").read_text(encoding="utf-8").splitlines()
    for mode, path, output in (("kernel", o.kernel_record, o.kernel_log),
                               ("sample", o.record, o.log)):
        with tempfile.TemporaryDirectory(dir=o.tmp_root) as tmp:
            order, _, terms = observer_check.generate(Path(tmp), mode)
            verify_record.receipts(path, Path(tmp), order, {})
        if output:
            text = output.read_text(encoding="utf-8")
            if "ExAudit  exit=0" not in text or "PASS  elapsed=" not in text:
                raise ValueError("Build did not complete successfully.")
            result = verify_record.dependencies(text.split("ExAudit  exit=0")[-1],
                                                terms, {}, observer_check.audit)
            if result.splitlines() != expected[:1+len(terms)]:
                raise ValueError("Changed dependency report in " + mode)
            print(mode, len(terms), "declaration checks passed.")
    print("PASS  Receipts only. Run observer_check.py to recompile the Lean proofs.")


if __name__ == "__main__":
    main()
