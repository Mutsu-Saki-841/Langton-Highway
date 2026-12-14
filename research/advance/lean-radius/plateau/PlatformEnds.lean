import PlatformCover
import JointTies

/-! Twenty-eight possible endpoint scores. Below width 105 the
    ordinary endpoint is omitted, since it strictly loses in every
    certified region. The other twenty-seven scores are strict
    along each individual parameter. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Curves Motif Factor

def shortLast (B R : Nat) (j : Fin 17) :=
  min (B-shortRoot j) ((R-radius (shortAnchor j))/2)

def rootPrice (j : Fin 10) := Law.price j.val 5

def deepLast (B R : Nat) (j : Fin 10) :=
  min ((B-rootPrice j)/63) ((R-(146+2*j.val))/20)

def endShort (B R r : Nat) (j : Fin 17) := shortValue j (shortLast B R j) r
def endDeep (B R r : Nat) (j : Fin 10) := deepValue j (deepLast B R j) r

def scores (B R r : Nat) :=
  (List.finRange 17).map (endShort B R r) ++
  ((List.finRange 10).filter (fun j => decide (rootPrice j ≤ B))).map (endDeep B R r) ++
  if 105 ≤ r then [Y (n R) r] else []

def Listed (B R r : Nat) (s : Shape) (p : Site) (v : Nat) :=
  (∃ j, s = shortShape j ∧ p = shortAt j (shortLast B R j) ∧ v = endShort B R r j) ∨
  (∃ j, rootPrice j ≤ B ∧ s = champion ∧
    p = Deep.boxAnchor (j.val+deepLast B R j*10) ∧ v = endDeep B R r j) ∨
  (105 ≤ r ∧ v = Y (n R) r ∧ s = decoded 0x597F ∧
    ∃ k ≤ n R, p = later (-140,-123) k ∧ (k=n R ∨ r ≤ 104*k+1888))

theorem at_most (B R r : Nat) : (scores B R r).length ≤ 28 := by
  have lim := List.length_filter_le
    (fun j : Fin 10 => decide (rootPrice j ≤ B)) (List.finRange 10)
  simp only [scores,List.length_append,List.length_map,List.length_finRange] at *
  split <;> simp <;> omega

theorem score_iff {B R r v : Nat} :
    v ∈ scores B R r ↔
      (∃ j, v = endShort B R r j) ∨
      (∃ j, rootPrice j ≤ B ∧ v = endDeep B R r j) ∨
      (105 ≤ r ∧ v = Y (n R) r) := by
  simp only [scores,List.mem_append,List.mem_map,List.mem_filter,List.mem_finRange,
    decide_eq_true_eq,true_and,or_assoc]
  by_cases hi : 105 ≤ r
  · simp [hi,eq_comm]
  · simp [hi,eq_comm]

theorem listed_values {B R r v : Nat} :
    (∃ s p, Listed B R r s p v) ↔ v ∈ scores B R r := by
  rw [score_iff]
  constructor
  · rintro ⟨s,p,⟨j,_,_,h⟩ | ⟨j,ok,_,_,h⟩ | ⟨hi,h,_⟩⟩
    · exact Or.inl ⟨j,h⟩
    · exact Or.inr (Or.inl ⟨j,ok,h⟩)
    · exact Or.inr (Or.inr ⟨hi,h⟩)
  · rintro (⟨j,h⟩ | ⟨j,ok,h⟩ | ⟨hi,h⟩)
    · exact ⟨_,_,Or.inl ⟨j,rfl,rfl,h⟩⟩
    · exact ⟨_,_,Or.inr (Or.inl ⟨j,ok,rfl,rfl,h⟩)⟩
    · exact ⟨_,_,Or.inr (Or.inr ⟨hi,h,rfl,n R,Nat.le_refl _,rfl,Or.inl rfl⟩)⟩

theorem signed {r : Nat} (lo : 5 ≤ r) : 0 < rate r := by
  by_cases hi : 25 ≤ r
  · rw [large_rate hi]; decide
  · have h : ∀ i : Fin 20, 0 < rate (i.val+5) := by decide +kernel
    have eq := h ⟨r-5,by omega⟩
    dsimp only at eq
    rwa [Nat.sub_add_cancel lo] at eq

theorem short_strictly (j : Fin 17) {a b r : Nat} (lo : 5 ≤ r) (lt : a < b) :
    shortValue j a r < shortValue j b r := by
  unfold shortValue
  split
  · exact Nat.add_lt_add_left (Nat.mul_lt_mul_of_pos_right lt (signed lo)) _
  · have bound : ∀ i : Fin 17, shortLength i ≤ (Short.row i).e := by decide +kernel
    have := bound j
    unfold Short.E; omega

theorem deep_fee (j : Fin 10) (k : Nat) :
    Law.price (j.val+k*10) 5 = rootPrice j + k*63 := by
  rw [rootPrice,Law.price_narrow _ (by decide) (by decide),
      Law.price_narrow _ (by decide) (by decide),Law.value_step]
  rfl

theorem deep_grows (a t r : Nat) (pos : 0 < t) (lo : 5 ≤ r) :
    Law.price a r < Law.price (a+t*10) r := by
  by_cases hi : r ≤ 104
  · rw [Law.price_narrow _ lo hi,Law.price_narrow _ lo hi,Law.value_step]
    exact Nat.lt_add_of_pos_right (Nat.mul_pos pos (Law.long_margin lo hi).1)
  · have head := Law.whole a
    have safe : retained (Law.mass a) (r-104) ≤ Law.time a := by
      unfold retained at *
      simp only [Nat.sub_zero] at head
      omega
    have gap : retained (Law.mass (a+t*10)) (r-104) ≤ retained (Law.mass a) (r-104) + t*4160 := by
      simp only [retained,Law.mass_step,
        show Law.increment 1 = 1040 by decide,show Law.increment 2 = 1040 by decide,
        show Law.increment 3 = 1040 by decide,show Law.increment 4 = 1040 by decide,
        show Law.increment 5 = 0 by decide]
      omega
    rw [Law.price_wide _ (by omega),Law.price_wide _ (by omega),Law.time_step]
    omega

theorem deep_strictly (j : Fin 10) {a b r : Nat} (lo : 5 ≤ r) (lt : a < b) :
    deepValue j a r < deepValue j b r := by
  unfold deepValue
  rw [show j.val+b*10 = j.val+a*10+(b-a)*10 by omega]
  exact deep_grows _ _ _ (by omega) lo

theorem six_same {k t r : Nat} (le : k ≤ t) :
    Y k r = Y t r ↔ k = t ∨ r ≤ 104*k+1888 := by
  constructor
  · intro h
    by_cases e : k=t
    · exact Or.inl e
    right
    apply Nat.le_of_not_gt
    intro large
    have strict : Y k r < Y (k+1) r := Interval.step_y _ _ large
    have next := Y_mono (show k+1 ≤ t by omega) r
    omega
  · rintro (rfl|wide)
    · rfl
    · unfold Y; omega

end Langton.Exclusion.Radius.Joint.Platform
