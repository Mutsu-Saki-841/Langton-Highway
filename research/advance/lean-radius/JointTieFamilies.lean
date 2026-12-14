import JointTies

/-! Explicit witnesses for every large-enough tie budget. -/

namespace Langton.Exclusion.Radius.Joint.Interval

def onGrid (K R r : Nat) :=
  lower K ≤ R ∧ firstWidth K ≤ r ∧ R ≤ last K r

def sixIndex (K : Nat) := (6912*K-331605)/624
def sixRadius (K : Nat) := 140+2*sixIndex K
def sixWidth (K : Nat) := H K-167740-520*sixIndex K

def quickIndex (K : Nat) := (H K-43393-firstWidth K)/116
def quickRadius (K : Nat) := 141+2*quickIndex K
def quickWidth (K : Nat) := H K-43393-116*quickIndex K

theorem six_family {K : Nat} (large : 442 ≤ K) :
    onGrid K (sixRadius K) (sixWidth K) ∧ six K (sixRadius K) (sixWidth K) := by
  have ok : 432 ≤ K := by omega
  have good : six K (sixRadius K) (sixWidth K) := by
    refine (two_pieces ok).mpr (Or.inr ?_)
    unfold pieceFive n sixRadius sixWidth sixIndex H
    omega
  have right := (six_case ok good).2
  refine ⟨⟨?_,?_,(test ok).mp ⟨Nat.le_of_eq good,Nat.le_of_lt right⟩⟩,good⟩
  · unfold lower sixRadius sixIndex
    omega
  · unfold firstWidth sixWidth sixIndex H
    rcases (show K=442 ∨ K=443 ∨ K≥444 by omega) with h|h|h <;> omega

theorem quick_family {K : Nat} (large : 460 ≤ K) :
    onGrid K (quickRadius K) (quickWidth K) ∧ quick K (quickRadius K) (quickWidth K) := by
  have ok : 432 ≤ K := by omega
  have brief : 149078+6*quickWidth K ≤ H K := by
    unfold quickWidth quickIndex H firstWidth; omega
  have good : quick K (quickRadius K) (quickWidth K) := by
    unfold quick U m quickRadius quickWidth quickIndex H firstWidth; omega
  have left := (short_branch (R:=quickRadius K) ok brief).1
  refine ⟨⟨?_,?_,(test ok).mp ⟨Nat.le_of_lt left,Nat.le_of_eq good⟩⟩,good⟩
  · unfold lower quickRadius quickIndex H firstWidth; omega
  · unfold quickWidth quickIndex H firstWidth; omega

theorem six_start {K : Nat} (large : 432 ≤ K) :
    (∃ R r, onGrid K R r ∧ six K R r) ↔ 442 ≤ K := by
  constructor
  · rintro ⟨R,r,h,t⟩
    exact (six_lower large h.1 h.2.1 t).1
  · exact fun h => ⟨_,_,six_family h⟩

theorem quick_start {K : Nat} (large : 432 ≤ K) :
    (∃ R r, onGrid K R r ∧ quick K R r) ↔ 460 ≤ K := by
  constructor
  · rintro ⟨R,r,h,t⟩
    exact (quick_lower large h.2.2 h.2.1 t).1
  · exact fun h => ⟨_,_,quick_family h⟩

theorem first_examples :
    sixRadius 442 = 8868 ∧ sixWidth 442 = 460012 ∧
    quickRadius 460 = 43235 ∧ quickWidth 460 = 478603 ∧
    onGrid 460 43233 478719 ∧ quick 460 43233 478719 := by
  unfold onGrid quick
  decide +kernel

theorem repeat_six {K : Nat} (large : 442 ≤ K) :
    sixRadius (K+13) = sixRadius K + 288 ∧ sixWidth (K+13) = sixWidth K + 14976 := by
  unfold sixRadius sixWidth sixIndex H; omega

theorem repeat_quick {K : Nat} (large : 460 ≤ K) :
    quickRadius (K+29) = quickRadius K + 2936 ∧
    quickWidth (K+29) = quickWidth K + 30160 := by
  unfold quickRadius quickWidth quickIndex H firstWidth; omega

theorem twin {K R r : Nat} (large : 432 ≤ K) (mem : onGrid K R r)
    (tie : six K R r ∨ quick K R r) (S : Nat) :
    (onGrid K S r ∧ (six K S r ∨ quick K S r)) ↔ S = last K r ∨ S+1 = last K r := by
  constructor
  · rintro ⟨h,hit⟩
    exact last_two large h.1 h.2.2 hit
  intro step
  have prior := last_two large mem.1 mem.2.2 tie
  have far := Nat.le_trans (time_room large) (included (r:=r) large)
  refine ⟨⟨by omega,mem.2.1,by omega⟩,?_⟩
  rcases tie with a|a
  · have high := (six_case large a).1
    have endAt : last K r = 141+2*ordinaryIndex K r := if_neg (Nat.not_le.mpr high)
    have same : n S = n R := by unfold n; omega
    exact Or.inl (show six K S r from by unfold six; rw [same]; exact a)
  · have low := (quick_case large mem.2.2 a).1
    have endAt : last K r = 142+2*shortIndex K r := if_pos (Nat.le_of_lt low)
    have same : m S = m R := by unfold m; omega
    exact Or.inr (show quick K S r from by unfold quick; rw [same]; exact a)

end Langton.Exclusion.Radius.Joint.Interval
