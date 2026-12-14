import CornerProbe
import CornerRule

/-! A radius-independent value for the stationary candidates.
    The reduction holds at 153 in columns 6 to 10 and at 154 in
    column 5. The 27 growing endpoints still depend on the radius. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

def growth (B R r : Nat) :=
  ((List.finRange 17).filter (fun j => decide (shortAllowed B R j))).map (quick B R r) ++
  ((List.finRange 10).filter (fun j => decide (deepAllowed B R j))).map (finalValue B R r)

def independent (d : Array Card) (B r : Nat) :=
  (d.toList.filter fun w => decide (w.fee ≤ B)).map fun w => w.price r

def biggest : List Nat → Nat
  | [] => 0
  | v::xs => max v (biggest xs)

def extraScore (d : Array Card) (r B : Nat) := biggest (independent d B r)

def Simple (r L : Nat) (score : Nat → Nat) :=
  ∀ B R v, L ≤ R →
    (Optimum B R r v ↔ Best (score B :: growth B R r) v)

structure Saved (d : Array Card) (h : Hint) : Prop extends Facts d h where
  small : shadow d h = true

theorem growth_iff {B R r v} :
    v ∈ growth B R r ↔ (∃ j, shortAllowed B R j ∧ v = quick B R r j) ∨
      (∃ j, deepAllowed B R j ∧ v = finalValue B R r j) := by
  simp [growth,eq_comm]

theorem full_iff {d B R r v} :
    v ∈ menu d B R r ↔
      (∃ w ∈ d.toList, w.fee ≤ B ∧ radius w.pos ≤ R ∧ v = w.price r) ∨
        v ∈ growth B R r := by
  rw [growth_iff,menu_iff]

theorem independent_iff {d B r v} :
    v ∈ independent d B r ↔ ∃ w ∈ d.toList, w.fee ≤ B ∧ v = w.price r := by
  simp [independent,eq_comm,and_assoc]

theorem biggest_best {xs : List Nat} {y} (mem : y ∈ xs) :
    Best xs (biggest xs) := by
  induction xs generalizing y with
  | nil => contradiction
  | cons a xs ih =>
    by_cases up : biggest xs ≤ a
    · rw [biggest,Nat.max_eq_left up]
      refine ⟨by simp,?_⟩
      intro t ht
      rcases List.mem_cons.mp ht with rfl|h
      · exact Nat.le_refl _
      · exact Nat.le_trans ((ih h).2 _ h) up
    have seen : ∃ u, u ∈ xs := by
      cases xs with
      | nil => simp [biggest] at up
      | cons x tail => exact ⟨x,by simp⟩
    obtain ⟨u,hu⟩ := seen
    obtain ⟨inside,le⟩ := ih hu
    rw [biggest,Nat.max_eq_right (by omega : a ≤ biggest xs)]
    refine ⟨List.mem_cons_of_mem _ inside,?_⟩
    intro t ht
    rcases List.mem_cons.mp ht with rfl|h
    · omega
    · exact le _ h

theorem Saved.info {d h} (ok : Saved d h) {r} (lo : 5 ≤ r) (hi : r ≤ 10) :
    obstruction d r = true ∧ ∀ w ∈ d.toList, keeps d h w r = true := by
  have clean := ok.small
  simp only [shadow,Bool.and_eq_true,List.all_eq_true] at clean
  exact clean.2 r (by simp; omega)

theorem Saved.best {d h} (ok : Saved d h) (B r : Nat) :
    Best (independent d B r) (extraScore d r B) := by
  have clean := ok.small
  simp only [shadow,Bool.and_eq_true,List.any_eq_true,beq_iff_eq] at clean
  obtain ⟨w,mem,free,_⟩ := clean.1.1
  exact biggest_best (independent_iff.mpr ⟨w,mem,by omega,rfl⟩)

theorem Saved.paid {d h} (ok : Saved d h) {B R r} (lo : 5 ≤ r) (hi : r ≤ 10)
    (room : shadowRadius r ≤ R) : extraScore d r B ∈ menu d B R r := by
  obtain ⟨mem,le⟩ := ok.best B r
  obtain ⟨w,seen,cost,eq⟩ := independent_iff.mp mem
  have test := (ok.info lo hi).2 w seen
  rw [keeps,Option.any_eq_true] at test
  obtain ⟨u,get,hit⟩ := test
  have found := Array.mem_toList_iff.mpr (Array.mem_of_getElem? get)
  obtain ⟨price,close,high⟩ := of_decide_eq_true hit
  have upper := le _ (independent_iff.mpr ⟨u,found,by omega,rfl⟩)
  exact full_iff.mpr (Or.inl ⟨u,found,by omega,by omega,by omega⟩)

theorem Saved.simple {d h} (ok : Saved d h) {r L} (lo : 5 ≤ r) (hi : r ≤ 10)
    (large : shadowRadius r ≤ L) : Simple r L (extraScore d r) := by
  intro B R v room
  rw [ok.values lo hi]
  have selected : extraScore d r B ∈ menu d B R r :=
    ok.paid lo hi (by omega)
  have part (a : Nat) (seen : a ∈ extraScore d r B :: growth B R r) :
      a ∈ menu d B R r := by
    rcases List.mem_cons.mp seen with rfl|hit
    · exact selected
    · exact full_iff.mpr (Or.inr hit)
  constructor
  · rintro ⟨mem,le⟩
    refine ⟨?_,fun u q => le _ (part u q)⟩
    rcases full_iff.mp mem with ⟨w,seen,cost,_,eq⟩|g
    · have upper := (ok.best B r).2 v (independent_iff.mpr ⟨w,seen,cost,eq⟩)
      exact List.mem_cons.mpr (Or.inl (Nat.le_antisymm upper (le _ selected)))
    · exact List.mem_cons_of_mem _ g
  · rintro ⟨mem,le⟩
    refine ⟨part _ mem,?_⟩
    intro a q
    rcases full_iff.mp q with ⟨w,seen,cost,_,eq⟩|g
    · refine Nat.le_trans ?_ (le _ (List.mem_cons_self ..))
      exact (ok.best B r).2 _ (independent_iff.mpr ⟨w,seen,cost,eq⟩)
    · exact le _ (List.mem_cons_of_mem _ g)

end Langton.Exclusion.Radius.Joint.Corner
