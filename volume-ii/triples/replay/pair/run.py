"""Bind the independent two-site checker to the three released input tables.

Python 3.10+. No imports from either volume. No file writes.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from subprocess import PIPE, run

SIZE = (2274567, 82675, 506)
SHA = (
    "f2885d5c388e17f7db71d387f0f0f0e4165c1884ff3f159e055c20449f9d682c",
    "313a0a713da4f3db2ce8c124d3a9f1bc27713ea4cab5568ec74f23f438ef3628",
    "fade68f3e55434f8e81a4ed8f7e39493510c163b03e48571a185d9221ce9eea9",
)
DEFAULT = Path(__file__).resolve().parents[3] / "bin" / "all"


def fingerprint(path, d):
    digest = sha256()
    size = 0
    with path.open("rb") as table:
        for block in iter(lambda: table.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    value = digest.hexdigest()
    if size != 20 * SIZE[d] or value != SHA[d]:
        raise ValueError(("not the released pair table", d, size, value))
    print(f"d{d}: {size} bytes sha256 {value}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("sample", "cover", "bounds", "all"))
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--plans", type=Path, default=DEFAULT)
    args = parser.parse_args()
    tables = [args.plans / f"d{i}.bin" for i in range(3)]
    for d, path in enumerate(tables):
        fingerprint(path, d)
    result = run([str(args.exe.resolve()), args.mode, *(str(p) for p in tables)],
                 stdout=PIPE, text=True, encoding="ascii")
    print(result.stdout, end="", flush=True)
    result.check_returncode()
    lines = result.stdout.splitlines()
    last = f"OK {args.mode}"
    if args.mode == "sample":
        last = "SAMPLE ONLY. No claim of exhaustive verification."
    if not lines or lines[-1] != last:
        raise ValueError("checker did not report completion in the requested mode")
    if args.mode == "cover":
        print("Coverage and 0/1-site bounds only. Two-site orbits not replayed.")
    elif args.mode == "bounds":
        print("Two-site bounds on the listed rows only. Run cover on the same tables.")
    elif args.mode == "all":
        print("Verified the two-site input cover and the 0/1/2-site upper bounds.")
    print("No three-site continuation was checked.")


if __name__ == "__main__":
    main()
