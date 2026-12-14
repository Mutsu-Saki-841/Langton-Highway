"""Read the proposed records without interpreting their mathematical claims."""
from pathlib import Path
import re


def generate(file: Path, dest: Path):
    rows = file.read_text(encoding="ascii").splitlines()
    if not rows or any(not re.fullmatch(r"-?[0-9]+(?:,-?[0-9]+){9}", r) for r in rows):
        raise ValueError("Expected ten signed decimal integers per card")
    chunks = ['"' + ";".join(rows[i:i+64]) + '"' for i in range(0,len(rows),64)]
    source = """import CornerProbe

/-! The raw list records tentative witnesses. Every card is audited
    from its actual initial configuration before it is used. -/

namespace Langton.Exclusion.Radius.Joint.Corner

def deck := readCards [
  """ + ",\n  ".join(chunks) + """]

def prepared := planes deck

def hints := makeHint deck prepared

def directTest := near deck hints

def rayTest := rays deck hints

end Langton.Exclusion.Radius.Joint.Corner
"""
    (dest / 'CornerTable.lean').write_text(source,encoding="utf8",newline="\n")
