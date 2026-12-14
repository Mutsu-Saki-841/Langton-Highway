"""Regenerate the compact tables checked by the Lean kernel. Nothing here is trusted."""
from pathlib import Path
import argparse
from verify import WEIGHT, rows, eliminate, factors_at, score_table

FOLDER = Path(__file__).resolve().parent.parent / "lean-nine"


def point(t):
    return f"({t[0]},{t[1]})"


def encoded(u, vars, values):
    assert all(-524288 <= x < 524288 for x in values)
    v = ",".join(map(point, vars))
    code = "".join(f"{x+524288:05x}" for x in reversed(values))
    return f"⟨{point(u)},[{v}],0x{code}⟩"


def groups(s, tables):
    terms = [(u, v) for p, u, v in factors_at(s, tables, keep_zero=True)]
    log = []
    top, _ = eliminate(terms, log)
    assert top == next(row[1] for row in rows("edges.csv") if row[0] == s)
    # The positional input terms are costlier to reduce than packed messages.
    # Split a large conjunction into independent kernel reductions.
    active = [set(u) for u, _ in terms]
    chunks = [[]]
    budget = 0
    for u, variables, values in log:
        usage = sum(u in v for v in active)
        active = [v for v in active if u not in v]
        charge = (len(values)*2)*(usage+1)
        if chunks[-1] and budget+charge > 2048:
            chunks.append([])
            budget = 0
        chunks[-1].append(encoded(u, variables, values))
        budget += charge
    return chunks


def one(s, tables):
    chunks = groups(s, tables)
    x, y, z = ("."+t.lower() for t in s)
    bound = f"(rank9 {y} {z} - rank9 {x} {y} - 1)"
    place = f"(initial {x} {y} {z})"
    body = []
    proofs = []
    names = []
    for i, chunk in enumerate(chunks):
        name = f"data{s}_{i}"
        names.append(name)
        theorem = f"test{s}_{i}"
        proofs.append(theorem)
        body.append(f"private def {name} : List Message := [\n  " + ",\n  ".join(chunk) + "]")
        test = "valid" if i+1 < len(chunks) else f"cert {bound}"
        body.append(f"private theorem {theorem} : {test} {name} {place} = true := by decide +kernel")
        place = f"(advanceList {name} {place})"
    proof = proofs[-1]
    for i in reversed(range(len(chunks)-1)):
        proof = f"(combine _ {names[i]} _ _ {proofs[i]} {proof})"
    all_data = names[-1]
    for name in reversed(names[:-1]):
        all_data = f"({name} ++ {all_data})"
    body.append(f"""theorem edge{s} (B : Tape)
    (fit : ∀ q b, probe q (history (mark ++ tok {x} ++ tok {y} ++ tok {z})) = some b → B q = b) :
    EdgeClaim {x} {y} {z} B :=
  edgeVerified {x} {y} {z} {all_data}
    {proof} B fit""")
    return "\n\n".join(body)


def module(suffix, triples, tables):
    intro = """import NineScoreChunk

/-! Generated integer messages. Each local replacement is checked in the kernel. -/
namespace Langton.Nine.Elim
open Entry
set_option Elab.async false
set_option maxRecDepth 100000
set_option maxHeartbeats 250000000

"""
    body = "\n\n".join(one(s, tables) for s in triples if s[0] == suffix)
    return intro + body + "\n\nend Langton.Nine.Elim\n"


def final(triples):
    lines = "\n".join(f"  · exact edge{s} B fit" for s in triples)
    return f"""import NineScoreSym
import NineScoreDataA
import NineScoreDataB
import NineScoreDataC
import NineScoreDataD

namespace Langton.Nine
open Elim
set_option maxRecDepth 50000
set_option maxHeartbeats 100000000

theorem localCertificate : LocalCertificate := by
  intro x y z B good fit
  cases x <;> cases y <;> cases z <;> simp only [ok,Bool.false_eq_true] at good
{lines}

#print axioms localCertificate
end Langton.Nine
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    tables = score_table()
    triples = [s for s, *_ in rows("edges.csv")]
    code = "0x" + "".join(f"{x:03x}" for x in reversed(WEIGHT))
    assert code in (FOLDER / "NineScoreBase.lean").read_text(encoding="utf-8")
    for suffix in "ABCD ":
        if suffix == " ":
            path = FOLDER / "NineScore.lean"
            src = final(triples)
        else:
            path = FOLDER / f"NineScoreData{suffix}.lean"
            src = module(suffix, triples, tables)
        if args.write:
            path.write_text(src, encoding="utf-8", newline="\n")
        assert path.read_text(encoding="utf-8") == src
        print(path.name, len(src.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()

