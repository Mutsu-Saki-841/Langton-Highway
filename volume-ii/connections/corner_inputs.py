"""Input for the second visit to a mixed vertex of the affine graph."""
from pathlib import Path
from collections import Counter
import sys, gzip
from replay import W, check


def generate(path: Path, output: Path, limit: int):
    check(13 <= limit <= 22, "charge cap")
    count = Counter()
    with output.open("w", encoding="ascii") as out:
        for shard in range(3):
            with gzip.open(path / f"leaves-{shard}.txt.gz", "rt") as inp:
                for row in inp:
                    ph, h, q, t, word = row.split()
                    h, q, ph = int(h), int(q), int(ph)
                    if q > limit or h == 0:
                        continue
                    check(len(word) == int(t) and word.endswith(7*W), "closure")
                    # The new incoming ray starts in the south (-f).
                    # A mixed old corner used this same half-ray either as
                    # incoming or as outgoing arm. A reversal could also
                    # have taken place wholly on the horizontal side.
                    for heading in ((0, 1, 3) if h == 2 else (0, (2-h)%4)):
                        print(q, heading, h, W[:ph]+word[:-728], file=out)
                        count[q,heading] += 1
        print(0, sum(count.values()), file=out)
    print("cap", limit, "rows", sum(count.values()), sorted(count.items()))


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
