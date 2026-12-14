import RadiusRapid

/-! The optional replay reads precisely starts 0 through e-21.
    A certified suffix recovered at e-20 proves there are no further
    defects. The first twenty artificial windows are never counted. -/

namespace Langton.Exclusion.Radius
open Fast Cost Motif

theorem twentyone (s : State) (i : Nat) :
    2*hist s (i+20) + bit (run (i+20) s) = block s 21 i := by
  rw [hist,hist20,block,block,Windows.pack_succ _ 20]

theorem nextCharge {s : State} {n k e r : Nat} {a : ByteArray} {p d h : UInt32}
    (clock : n+(k+1) = e) (hr : r ≤ 21)
    (path : Mark.run n s = image 1 a p d h.toNat)
    (inner : inside p) (hi : p.toNat < a.size) :
    let b := a.get p.toNat hi == 1
    let u := 2*h + if b then 1 else 0
    defects s r (n+1-20) = defects s r (n-20) +
      (if k < e-20 then charge r u.toNat else 0) := by
  dsimp only
  by_cases late : 20 ≤ n
  · let i := n-20
    have clock' : n = i+20 := by omega
    have raw : 2*h.toNat + (if a.get p.toNat hi == 1 then 1 else 0) =
        block s 21 i := by
      rw [←twentyone,←clock',hist,←mark_read,path,bit,observer _ _ inner hi]
      rfl
    have small : block s 21 i < 2^21 :=
      Windows.pack_bound _ (fun _ => Windows.bit_bound _) _
    have exactRaw : (2*h + if a.get p.toNat hi == 1 then 1 else 0).toNat =
        block s 21 i := by
      cases cond : (a.get p.toNat hi == 1) <;>
        simp [cond,UInt32.toNat_add,UInt32.toNat_mul] at raw ⊢ <;> omega
    rw [show n+1-20=i+1 by omega,if_pos (by omega : k < e-20),exactRaw,
      charge_formula hr,Cost.defects_add]
  · rw [show n+1-20=0 by omega,show n-20=0 by omega,if_neg (by omega : ¬k<e-20),Nat.add_zero]

theorem review_sound {s : State} {n k e r z v : Nat} {a : ByteArray} {p d h : UInt32}
    (clock : n+k = e) (hr : r ≤ 21) (dir : d.toNat < 4)
    (path : Mark.run n s = image 1 a p d h.toNat)
    (paid : defects s r (n-20) = z)
    (ok : review (charge r) e k p d h z a = some v) :
    defects s r (e-20) = v := by
  induction k generalizing n a p d h z with
  | zero =>
    rw [review,Option.some.injEq] at ok
    rw [←clock]; exact paid.trans ok
  | succ k ih =>
    rw [review] at ok
    split at ok
    · rename_i addr
      split at ok
      · rename_i hi
        let b := a.get p.toNat hi == 1
        have nd : (nextDir d b).toNat < 4 := by
          rw [dir_eq dir]; exact Nat.mod_lt _ (by decide)
        have go := (mark_run_last s n).trans ((congrArg Mark.step path).trans
          (Cost.next_image addr hi dir (by decide) h))
        have bill := nextCharge clock hr path addr hi
        rw [paid] at bill
        exact ih (n:=n+1) (by omega) nd go bill ok
      · contradiction
    · contradiction

theorem recount_exact {s : Shape} {e r v : Nat} (fit : fits s) (stop : Cost.Stop (seed s) e)
    (late : 20 ≤ e) (hr : r ≤ 21) (ok : recount s e r = some v) :
    defects (seed s) r e = v := by
  have initial : Mark.run 0 (seed s) = image 1 (paint 1 s blankBytes) 295296 0 1 := by
    apply congrArg (State.mk origin)
    funext q
    rw [probe_paint virgin.size fit,laminar (t:=1) virgin (by decide)]
    simp
  rw [defects_stable _ r (e-20) e (rewind stop late) (by omega)]
  exact review_sound (n:=0) (k:=e) (z:=0) (by simp) hr (by decide) initial rfl ok

end Langton.Exclusion.Radius
