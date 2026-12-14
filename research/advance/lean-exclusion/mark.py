"""Instantiate the release strip argument with a 20-bit observer.

Only the marked update and the fee are new. Reusing the original proofs
avoids a parallel copy of 800 lines of translation and splicing arguments.
The generated file is ordinary Lean checked from source.
"""
from pathlib import Path

SOURCES = ("Transfer", "Splice", "Translation", "Accounting", "Pump", "WideBase",
           "WideTransfer", "WideSplice", "WideAccounting", "WidePump")


def generate(formal: Path, dest: Path):
    ant = (formal / "Ant.lean").read_text(encoding="utf-8")
    header = """import Ant

/- The head, tape, colours and motions are those in Ant.lean.
   The replacement observer stores a residue without a sentinel.
   Charges for the first 20 steps may overcount. -/
namespace Langton.Exclusion.Mark

def remember (hist b : Nat) : Nat := (2*hist+b) % 1048576

"""
    body = ant[ant.index("def nextHead "):ant.index("def flip ")]
    body += ant[ant.index("def step "):ant.index("/-- The argument")]
    body += """def fee (illegal : Nat → Nat) (s : State) : Nat :=
  illegal (2*s.head.hist + bit s)

"""
    body += ant[ant.index("def cost "):ant.index("/-- A crossing")]
    body += ant[ant.index("def crossings "):ant.index("end Langton")]
    out = header + body + "end Langton.Exclusion.Mark\n"
    for name in SOURCES:
        text = (formal / (name + ".lean")).read_text(encoding="utf-8")
        text = "\n".join(line for line in text.splitlines()
                         if not line.startswith("import "))
        if name == "Accounting":
            old = "if e.1.hist < 512 then 0 else illegal ((2 * e.1.hist + (if e.2 then 1 else 0)) % 1024)"
            assert text.count(old) == 1
            text = text.replace(old, "illegal (2 * e.1.hist + (if e.2 then 1 else 0))")
        out += "\n-- From formal/" + name + ".lean\n"
        out += text.replace("Langton", "Langton.Exclusion.Mark") + "\n"
    (dest / "ExPump.lean").write_text(out, encoding="utf-8")
