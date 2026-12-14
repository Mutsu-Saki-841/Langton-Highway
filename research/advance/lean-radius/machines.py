"""One generic copy of the release pump proof.

Only the history register is parameterized. Lean, not the substitutions
below, checks the resulting theorem statements and every proof. The
original ExPump remains necessary for the existing fast replay results.
"""

from pathlib import Path
import mark

HEADER = """import Ant

/-! The strip theorem holds with any deterministic update of the
    observer register. Apart from this class all source proofs are
    copied by the builder from the original release modules. -/
class Langton.Exclusion.Codec where
  update : Nat → Nat → Nat

set_option linter.unusedSectionVars false
variable [Langton.Exclusion.Codec]

namespace Langton.Exclusion.Sensor

def remember (hist b : Nat) : Nat := Codec.update hist b

"""


def generate(formal: Path, dest: Path):
    path = dest / 'ExPump.lean'
    if not path.exists():
        mark.generate(formal, dest)
    base = path.read_text(encoding='utf8')
    source = HEADER + base[base.index('def nextHead '):].replace(
        'Langton.Exclusion.Mark', 'Langton.Exclusion.Sensor')
    (dest / 'RadiusPump.lean').write_text(source, encoding='utf8')
