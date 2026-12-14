import NineEntryStandard
import NinePotential
import NineScore

/-! Public theorems. No eventual-standardity assumption appears here.
Finite ink means that a finite list covers the black cells on the whole
integer plane. Admissible uses the exact mass and normalized pose. -/
namespace Langton.Nine
open Entry Thirteen
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

theorem descent : Descent := Global.decreases localCertificate

variable {s : State} {m r : Nat}

theorem attraction (fin : FiniteInk s) (leg : Entry.Nine s) : ∃ i, StandardAt s i :=
  viaDescent descent fin leg

theorem zeroNine (fin : FiniteInk s) (quiet : Quiet s 9) : ∃ i, Exact s i :=
  firstTime (attraction fin ((quietIff _ _).mp quiet))

theorem quietIffNine (fin : FiniteInk s) (lo : 9 ≤ r) (hi : r ≤ 12) :
    Quiet s r ↔ Quiet s 9 := Bridge.quiet descent fin lo hi

theorem sameLast (fin : FiniteInk s) (lo : 9 ≤ r) (hi : r ≤ 12) (i : Nat) :
    LastBad s r i ↔ LastBad s 9 i := Bridge.last descent fin lo hi i

theorem sharpZeroRange (r : Nat) :
    (∀ t : State, FiniteInk t → (Quiet t r ↔ Quiet t 9)) ↔ 9 ≤ r ∧ r ≤ 12 :=
  Bridge.quietRange descent r

theorem sharpLastRange (r : Nat) :
    (∀ t : State, FiniteInk t → ∀ i, LastBad t r i ↔ LastBad t 9 i) ↔
    9 ≤ r ∧ r ≤ 12 := Bridge.lastRange descent r

/-- No normalization is needed for the upper bound or equality words. -/
theorem bound (mass : Mass s m) (leg : Entry.Nine s) :
    ∃ i, Exact s i ∧ Limit s m i := Bridge.entryBound descent mass leg

theorem admissibleIff (m r : Nat) (lo : 9 ≤ r) :
    (∃ t, Admissible t m r) ↔ 11 ≤ m := Bridge.allMass descent m r lo

/-- The formula latest m, the explicit tape seed m, and uniqueness
among all admissible states, including unvisited cells. -/
theorem exactMaximum (m r : Nat) (hm : 11 ≤ m) (lo : 9 ≤ r) (hi : r ≤ 12) :
    Admissible (Entry.seed m) m r ∧ Exact (Entry.seed m) (latest m) ∧
    (∀ t, Admissible t m r →
      ∃ i, Exact t i ∧ i ≤ latest m ∧ (i = latest m ↔ t = Entry.seed m)) :=
  Bridge.maximum descent m r hm lo hi

theorem uniqueMaximum (m r : Nat) (lo : 9 ≤ r) (hi : r ≤ 12) :
    (∃ t, (Admissible t m r ∧ Exact t (latest m)) ∧
       ∀ u, Admissible u m r ∧ Exact u (latest m) → u=t) ↔ 11 ≤ m :=
  Bridge.unique descent m r lo hi

/-- At every width at least nine. For r ≥ 13 the maximum is zero. -/
theorem allLengths (m r : Nat) (hm : 11 ≤ m) (lo : 9 ≤ r) :
    (∃ t, Admissible t m r ∧ Exact t (maximumTime m r)) ∧
    (∀ t, Admissible t m r → ∃ i, Exact t i ∧ i ≤ maximumTime m r) :=
  Bridge.allMax descent m r hm lo

/-- Nine is the least width giving a uniform bound on eventual entry
as a function of the number of initially black cells. At widths below
nine, even the already eventually standard family with mass 16 suffices. -/
theorem uniformEntryIff (r : Nat) : UniformEntry r ↔ 9 ≤ r :=
  Bridge.uniform descent r

#print axioms allLengths
#print axioms uniformEntryIff
#print axioms descent
#print axioms attraction
#print axioms zeroNine
#print axioms quietIffNine
#print axioms sameLast
#print axioms sharpZeroRange
#print axioms sharpLastRange
#print axioms bound
#print axioms admissibleIff
#print axioms exactMaximum
#print axioms uniqueMaximum
end Langton.Nine
