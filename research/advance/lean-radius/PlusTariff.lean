import PlusBins
import PlusCoverage

/-! Witnesses in the initial part of each price table, and arithmetic
    facts shared with the affine part. A "key" represents one ordered
    canonical shape and its two support minima. -/

namespace Langton.Exclusion.Radius.Plus
open Menu Motif

def AllBins : Prop := ∀ i : Fin 5, finiteBins (i.val+6) = true
def Families : Prop := ∀ j : Fin 17, family j = true
def Crossings : Prop := ∀ i : Fin 5, crossing (i.val+6) = true

def Matches (s : Shape) (p : Site) (r b : Nat) : Prop :=
  ∃ a ∈ winners r b, s = decoded a.1 ∧ p = a.2

def Realized (a : Key) (r b : Nat) : Prop :=
  decoded a.1 ∈ shapes4 ∧ Count 5 (boardAt (decoded a.1) a.2) b ∧
    Count r (boardAt (decoded a.1) a.2) (best r b)

theorem permit_iff {s p r b u} : permit false s p b r u = true ↔
    u < best r b ∨ (u = best r b ∧ Matches s p r b) := by
  simp only [permit,Matches,Bool.or_eq_true,Bool.and_eq_true,Bool.not_false,
    true_and,beq_iff_eq,decide_eq_true_eq,List.any_eq_true,realizes]
  apply or_congr Iff.rfl
  apply and_congr Iff.rfl
  apply exists_congr; intro a
  rw [and_comm (a:=a.2=p),eq_comm (a:=a.2)]

theorem menu_parameters {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    Law.shortGain r = slope r ∧ 0 < slope r ∧
    280 ≤ exactStart r ∧ exactStart r ≤ 299 ∧ exactStart r ≤ atMostStart r ∧
    Menu.offset r < slope r * exactStart r := by
  have checked : ∀ i : Fin 5, let w := i.val+6
      Law.shortGain w = slope w ∧ 0 < slope w ∧
      280 ≤ exactStart w ∧ exactStart w ≤ 299 ∧ exactStart w ≤ atMostStart w ∧
      Menu.offset w < slope w * exactStart w := by decide +kernel
  have z := checked ⟨r-6,by omega⟩
  dsimp only at z; rwa [Nat.sub_add_cancel lo] at z

theorem high_price {r b : Nat} (h : exactStart r ≤ b) :
    best r b = affine r b ∧ winners r b = [favoured b] :=
  ⟨if_neg (Nat.not_lt.mpr h),if_neg (Nat.not_lt.mpr h)⟩

theorem matched_high {r b : Nat} {s : Shape} {p : Site} (h : exactStart r ≤ b) :
    Matches s p r b ↔ s = decoded 0x453A ∧ p = (425-2*(b:Int),454-2*(b:Int)) := by
  simp only [Matches,(high_price h).2,List.mem_singleton,exists_eq_left,favoured]

theorem hit_sound {r f : Nat} {a : Key} (lo : 6 ≤ r) (hi : r ≤ 10)
    (ok : hit r f a) : Realized a r f := by
  simp only [hit,Bool.and_eq_true,beq_iff_eq,Option.any_eq_true,decide_eq_true_eq] at ok
  obtain ⟨anchor,z,found,⟨late,b⟩,value⟩ := ok
  obtain ⟨_,stop,paid⟩ :=
    tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) found
  refine ⟨decoded_ok anchor,?_,?_⟩
  · have v : defects _ 5 _ = f :=
      (receipt (z:=z) stop paid late (by decide : 5 ≤ 5) (by decide)).trans b
    rw [←v]; exact count_at stop.read.standard _
  · have v := (receipt (z:=z) stop paid late (by omega : 5 ≤ r) hi).trans value
    rw [←v]; exact count_at stop.read.standard _

theorem AllBins.finite (ok : AllBins) {r f : Nat} (lo : 6 ≤ r) (hi : r ≤ 10)
    (early : f < max 285 (exactStart r)) :
    (∃ a, a ∈ winners r f) ∧ ∀ a ∈ winners r f, Realized a r f := by
  have check := ok ⟨r-6,by omega⟩
  dsimp only at check
  rw [Nat.sub_add_cancel lo] at check
  have row := List.all_eq_true.mp check f (List.mem_range.mpr early)
  simp only [bin,Bool.and_eq_true,Bool.not_eq_true',List.all_eq_true] at row
  refine ⟨?_,fun a h => hit_sound lo hi (row.2 a h)⟩
  have nonempty := row.1
  cases eq : winners r f with
  | nil => rw [eq] at nonempty; contradiction
  | cons a rest => exact ⟨a,List.mem_cons_self ..⟩

end Langton.Exclusion.Radius.Plus
