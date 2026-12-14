import NineScoreCache

/-! Keep the first occurrence of every anchor in its original order.
On the checked grid the membership test uses one exact integer. -/
namespace Langton.Nine
open Entry Elim
set_option maxRecDepth 70000
set_option maxHeartbeats 50000000

namespace Dedup

def collect : List Point → List Point → Nat → List Point
  | [], acc, _ => acc.reverse
  | p :: l, acc, m =>
    if m.testBit (ix p) then collect l acc m
    else collect l (p :: acc) (m ||| (1 <<< ix p))

def Reflects (acc : List Point) (m : Nat) : Prop :=
  ∀ q, grid q = true → (m.testBit (ix q) = true ↔ q ∈ acc)

theorem reflect_more {acc : List Point} {m : Nat} (h : Reflects acc m)
    (p : Point) (hp : grid p = true) : Reflects (p :: acc) (m ||| (1 <<< ix p)) := by
  intro q gq
  simp only [Nat.testBit_or,Bool.or_eq_true,Nat.one_shiftLeft,
    Nat.testBit_two_pow,h q gq,List.mem_cons]
  simp [grid_inj p q hp gq,or_comm,eq_comm]

theorem exact (l acc : List Point) (m : Nat) (h : Reflects acc m)
    (inside : l.all grid = true) :
    collect l acc m = List.eraseDupsBy.loop (· == ·) l acc := by
  induction l generalizing acc m with
  | nil => rw [collect,List.eraseDupsBy.loop.eq_1]
  | cons p l ih =>
    simp only [List.all_cons,Bool.and_eq_true] at inside
    have eq : acc.any (p == ·) = m.testBit (ix p) := by
      apply Bool.eq_iff_iff.mpr
      rw [h p inside.1]
      simp [List.any_eq_true]
    rw [collect,List.eraseDupsBy.loop.eq_2,eq]
    cases m.testBit (ix p) with
    | false => exact ih (p :: acc) _ (reflect_more h p inside.1) inside.2
    | true => exact ih acc m h inside.2

end Dedup

def fastAnchors (H : Table) : List Point :=
  let l := H.flatMap fun z => corners z.1
  if l.all grid then Dedup.collect l [] 0 else anchors H

theorem fastAnchors_eq (H : Table) : fastAnchors H = anchors H := by
  unfold fastAnchors
  dsimp only
  split
  next h => exact Dedup.exact _ [] 0 (by simp [Dedup.Reflects]) h
  next => rfl

end Langton.Nine
