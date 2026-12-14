"""Create small top-level Lean native checks and a checked partition.

All work is over lists defined in Lean. The Python code chooses work units
only. Short aggregate theorems check exact concatenation. Long aggregates
use take_append_drop at every boundary and check that the remainder is empty.
"""
from pathlib import Path


def partition(dest, name, source, predicate, count, size, imports="ExKernel"):
    """Return the names of the independently compilable shard modules."""
    names, terms = [], []
    opening = "namespace Langton.Exclusion\n\n"
    ending = "\n\nend Langton.Exclusion\n"
    for start in range(0, count, size):
        ident = f"{name}Part{start:05d}"
        term = f"((({source}).drop {start}).take {size})"
        statement = f"theorem {ident}_ok : {term}.all {predicate} = true := by native_decide"
        (dest / (ident + ".lean")).write_text(
            f"import {imports}\n\n" + opening + statement + ending, encoding="utf-8")
        names.append(ident)
        terms.append(term)
    final = "\n".join("import " + n for n in names) + "\n\n" + opening
    if len(names) > 100:
        final += """private theorem combine {x : List Shape} {n k : Nat} {p : Shape → Bool}
    (first : ((x.drop n).take k).all p = true)
    (next : (x.drop (n+k)).all p = true) : (x.drop n).all p = true := by
  rw [← List.drop_drop] at next
  rw [← List.take_append_drop k (x.drop n), List.all_append, first, next]
  rfl

"""
        final += f"set_option maxHeartbeats 2000000 in\ntheorem {name}_ok : ({source}).all {predicate} = true := by\n"
        final += f"  have eof : ({source}).drop {len(names)*size} = [] := by native_decide\n"
        final += f"  have rest{len(names)} : (({source}).drop {len(names)*size}).all {predicate} = true := by rw [eof]; rfl\n"
        for i in reversed(range(len(names))):
            final += f"  have rest{i} := combine {names[i]}_ok rest{i+1}\n"
        final += "  rwa [List.drop_zero] at rest0" + ending
        (dest / (name + ".lean")).write_text(final, encoding="utf-8")
        return names
    final += f"theorem {name}_ok : ({source}).all {predicate} = true := by\n"
    final += "  have splitList : (" + source + ") =\n    "
    final += " ++\n    ".join(terms) + " := by native_decide\n"
    final += "  rw [splitList]\n  simp only [List.all_append, Bool.true_and,\n    "
    final += ",\n    ".join(n + "_ok" for n in names) + "]" + ending
    (dest / (name + ".lean")).write_text(final, encoding="utf-8")
    return names


def near_six(dest: Path):
    return partition(dest, "ExNearSix", "connectedShapes 6", "checkNear", 307, 16)


def near_seven(dest: Path):
    return partition(dest, "ExNearSeven", "shapes 6", "checkNear", 760, 20)

def all_rays(dest: Path):
    return partition(dest, "ExAllRays", "catalogue", "classified", 67766, 1024, "ExBoxKernel")

def all_near(dest: Path):
    return partition(dest, "ExAllNear", "catalogue", "Fast.checked", 67766, 256, "ExFullKernel")
