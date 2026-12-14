"""Extract only the square ray certificates from the archived census."""
import gzip
from pathlib import Path
import sys
out=Path(sys.argv[1] if len(sys.argv)>1 else "tmp/advance-budget")
out.mkdir(parents=True,exist_ok=True)
target=out/"branches.csv"
with gzip.open("data/branches.csv.gz","rb") as file, (out/"branches.part").open("wb") as result:
    header=file.readline().strip()
    if not header.startswith(b"group,mask,"):
        raise ValueError("unknown branches schema")
    result.write(header[6:]+b"\n")
    count=0
    for row in file:
        if row.startswith(b"4x4,"):
            result.write(row[4:])
            count+=1
    if count!=1832969:
        raise ValueError(f"incomplete data: {count}")
(out/"branches.part").replace(target)
print("wrote",count,"records to",target)
