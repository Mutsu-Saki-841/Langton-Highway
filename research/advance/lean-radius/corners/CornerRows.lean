import CornerCoverage
import PlatformFits

/-! A list of at most d.size + 27 scores with no lower cutoff on
    cost or radius. The five columns for the short families are
    explicitly tabulated. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

def cardScore (d : Array Card) (B R r : Nat) :=
  (d.toList.filter fun w => decide (w.fee ≤ B ∧ radius w.pos ≤ R)).map fun w => w.price r

def shortAllowed (B R : Nat) (j : Fin 17) :=
  shortRoot j ≤ B ∧ radius (shortAnchor j) ≤ R

def deepAllowed (B R : Nat) (j : Fin 10) :=
  rootPrice j ≤ B ∧ 146+2*j.val ≤ R

instance (B R : Nat) (j : Fin 17) : Decidable (shortAllowed B R j) := by
  unfold shortAllowed; infer_instance

instance (B R : Nat) (j : Fin 10) : Decidable (deepAllowed B R j) := by
  unfold deepAllowed; infer_instance

def quick (B R r : Nat) (j : Fin 17) :=
  let k := shortLast B R j
  if r = 5 then shortRoot j+k else basis j r + k*rate r

def finalValue (B R r : Nat) (j : Fin 10) :=
  Law.value (j.val+deepLast B R j*10) r

def menu (d : Array Card) (B R r : Nat) :=
  cardScore d B R r ++
  ((List.finRange 17).filter (fun j => decide (shortAllowed B R j))).map (quick B R r) ++
  ((List.finRange 10).filter (fun j => decide (deepAllowed B R j))).map (finalValue B R r)

def Named (d : Array Card) (B R r : Nat) (s : Shape) (p : Site) (v : Nat) :=
  (∃ w ∈ d.toList, w.fee ≤ B ∧ radius p ≤ R ∧ w.Belongs s p ∧ v = w.price r) ∨
  (∃ j, shortAllowed B R j ∧ s = shortShape j ∧ p = shortAt j (shortLast B R j) ∧
    v = quick B R r j) ∨
  (∃ j, deepAllowed B R j ∧ s = champion ∧
    p = Deep.boxAnchor (j.val+deepLast B R j*10) ∧ v = finalValue B R r j)

def CanCover (d : Array Card) (B R r : Nat) (s : Shape) (p : Site) (v : Nat) :=
  Named d B R r s p v ∨ ∃ u ∈ menu d B R r, v < u ∨ (r = 5 ∧ v = u)

theorem size (d : Array Card) (B R r : Nat) :
    (menu d B R r).length ≤ d.size + 27 := by
  have lim := List.length_filter_le
    (fun w : Card => decide (w.fee ≤ B ∧ radius w.pos ≤ R)) d.toList
  have a := List.length_filter_le
    (fun j : Fin 17 => decide (shortAllowed B R j)) (List.finRange 17)
  have b := List.length_filter_le
    (fun j : Fin 10 => decide (deepAllowed B R j)) (List.finRange 10)
  simp only [menu,cardScore,List.length_append,List.length_map,List.length_finRange,
    Array.length_toList] at *
  omega

theorem menu_iff {d B R r v} :
    v ∈ menu d B R r ↔
      (∃ w ∈ d.toList, w.fee ≤ B ∧ radius w.pos ≤ R ∧ v = w.price r) ∨
      (∃ j, shortAllowed B R j ∧ v = quick B R r j) ∨
      (∃ j, deepAllowed B R j ∧ v = finalValue B R r j) := by
  simp only [menu,cardScore,List.mem_append,List.mem_map,List.mem_filter,List.mem_finRange,
    decide_eq_true_eq,true_and,or_assoc,and_assoc]
  simp only [eq_comm]

theorem raw_short (ok : ShortProfiles) (data : Prices) {B R r} (j : Fin 17)
    (lo : 5 ≤ r) (hi : r ≤ 10) : endShort B R r j = quick B R r j := by
  unfold endShort quick
  dsimp only
  split
  · rename_i first; subst r
    exact count_unique _ _ _ _ (short_bill ok _ _ lo) (short_cost _ _)
  · exact priced_all data _ _ (by omega) hi

theorem raw_deep {B R r} (j : Fin 10)
    (lo : 5 ≤ r) (hi : r ≤ 10) : endDeep B R r j = finalValue B R r j :=
  Law.price_narrow _ lo (by omega)

theorem Backed.mem {d B R r v s p} (ok : Backed d)
    (seen : Named d B R r s p v) : v ∈ menu d B R r := by
  rw [menu_iff]
  rcases seen with ⟨w,mem,fee,room,owns,rfl⟩ | ⟨j,fit,_,_,rfl⟩ | ⟨j,fit,_,_,rfl⟩
  · exact Or.inl ⟨w,mem,fee,Nat.le_trans (ok.card mem owns).2.1 room,rfl⟩
  · exact Or.inr (Or.inl ⟨j,fit,rfl⟩)
  · exact Or.inr (Or.inr ⟨j,fit,rfl⟩)

theorem menu_names {d B R r v} (entry : v ∈ menu d B R r) :
    ∃ s p, Named d B R r s p v := by
  rcases menu_iff.mp entry with ⟨w,mem,fee,room,rfl⟩ | ⟨j,fit,rfl⟩ | ⟨j,fit,rfl⟩
  · exact ⟨_,_,Or.inl ⟨w,mem,fee,room,w.root,rfl⟩⟩
  · exact ⟨_,_,Or.inr (Or.inl ⟨j,fit,rfl,rfl,rfl⟩)⟩
  · exact ⟨_,_,Or.inr (Or.inr ⟨j,fit,rfl,rfl,rfl⟩)⟩

theorem Backed.named {d B R r v s p} (ok : Backed d)
    (short : ShortProfiles) (prices : Prices) (long : Law.LongChecked)
    (lo : 5 ≤ r) (hi : r ≤ 10) (obs : Named d B R r s p v) :
    Point B R r s p v := by
  rcases obs with ⟨w,mem,fee,room,owns,rfl⟩ | ⟨j,⟨fee,room⟩,rfl,rfl,rfl⟩ |
      ⟨j,⟨fee,room⟩,rfl,rfl,rfl⟩
  · exact ok.physical mem owns fee room lo hi
  · rw [←raw_short short prices _ lo hi]
    exact short_hit short _ _ (by unfold shortLast; omega) (by unfold shortLast; omega) lo
  · rw [←raw_deep _ lo hi]
    apply placed long
    · rw [deep_fee]; unfold deepLast; omega
    · unfold deepLast; omega

end Langton.Exclusion.Radius.Joint.Corner
