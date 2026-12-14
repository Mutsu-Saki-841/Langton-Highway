import CountMass
import CornerShadow

/-! Numerical inequalities concerning actual menu values. All five
    peak rectangles include both endpoints on each axis. -/

namespace Langton.Exclusion.Radius.Joint.Corner.Ties

def blocks (d : Array Card) (r : Nat) :=
  (d.toList.filter Card.mobile).all fun w =>
    (menu d w.fee (cutoff w r) r).any fun v => decide (w.price r < v)

def edges (d : Array Card) (r : Nat) :=
  let x := peak r
  ((menu d x.B₂ x.R₂ r).all fun v => decide (v ≤ x.score)) &&
  ((menu d x.B₁ (x.R₂+1) r).any fun v => decide (x.score < v)) &&
  ((menu d (x.B₂+1) x.R₁ r).any fun v => decide (x.score < v))

def checked (d : Array Card) :=
  [6,7,8,9,10].all fun r => blocks d r && edges d r

structure Limits (d : Array Card) (h : Hint) : Prop extends Facts d h where
  costs : narrow d = true
  trace : lines d = true
  corners : checked d = true

theorem Limits.block {d h r} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    {w} (mem : w ∈ d.toList) (moves : w.mobile = true) :
    ∃ v ∈ menu d w.fee (cutoff w r) r, w.price r < v := by
  have test := ok.corners
  unfold checked at test
  have a := (Bool.and_eq_true _ _).mp (List.all_eq_true.mp test r (by simp; omega))
  have verify := List.all_eq_true.mp a.1 w (List.mem_filter.mpr ⟨mem,moves⟩)
  simpa only [List.any_eq_true,decide_eq_true_eq] using verify

theorem Limits.edge {d h r} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10) :
    (∀ v ∈ menu d (peak r).B₂ (peak r).R₂ r, v ≤ (peak r).score) ∧
    (∃ v ∈ menu d (peak r).B₁ ((peak r).R₂+1) r, (peak r).score < v) ∧
    (∃ v ∈ menu d ((peak r).B₂+1) (peak r).R₁ r, (peak r).score < v) := by
  have t := ((Bool.and_eq_true _ _).mp
    (List.all_eq_true.mp ok.corners r (by simp; omega))).2
  simpa only [edges,Bool.and_eq_true,List.all_eq_true,List.any_eq_true,
    decide_eq_true_eq,and_assoc] using t

theorem Limits.origin {d h r} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    {w} (mem : w ∈ d.toList) (eq : w.price r = (peak r).score) :
    w.fee = (peak r).B₁ ∧ w.code = (peak r).mask ∧ ∃ j, w.pos = later (peak r).root j := by
  have test := ((Bool.and_eq_true _ _).mp
    (List.all_eq_true.mp ok.trace r (by simp; omega))).1
  have a := List.all_eq_true.mp test w mem
  simp only [identifies,decide_eq_true_eq] at a
  obtain ⟨fee,code,pos⟩ := a eq
  exact ⟨fee,code,_,pos⟩

theorem Limits.locate {d h r} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (j : Nat) (early : j ≤ (peak r).run) :
    ∃ w ∈ d.toList, w.code = (peak r).mask ∧ w.pos = later (peak r).root j ∧
      w.fee = (peak r).B₁ ∧ w.price r = (peak r).score ∧
      (j = (peak r).run → w.mobile = true) := by
  have test := ((Bool.and_eq_true _ _).mp
    (List.all_eq_true.mp ok.trace r (by simp; omega))).2
  have a := List.all_eq_true.mp test j (List.mem_range.mpr (by omega))
  simpa only [realizes,List.any_eq_true,decide_eq_true_eq] using a

theorem Limits.rare {d h r} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    {w} (mem : w ∈ d.toList) (ne : w.price r ≠ (peak r).score) :
    mass (labels d.toList r) (w.price r) 0 + 27 < (peak r).count := by
  have test := List.all_eq_true.mp ok.costs r (by simp; omega)
  unfold light at test
  have a := List.all_eq_true.mp test (w.price r,capacity w r)
    (List.mem_map.mpr ⟨w,mem,rfl⟩)
  exact (of_decide_eq_true a).resolve_left ne

end Langton.Exclusion.Radius.Joint.Corner.Ties
