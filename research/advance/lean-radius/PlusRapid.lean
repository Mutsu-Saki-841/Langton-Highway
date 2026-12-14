import PlusRates

/-! The same board can be used up to 255 times. Each stamp certifies
    an independent run from the listed finite black set. -/

namespace Langton.Exclusion.Radius.Plus
open Fast Motif
open Cost (hist Stop next_image score)

theorem rapid_sound {s : State} {n k hint : Nat} {t : UInt8} {a : ByteArray} {p d h f g i j l v : UInt32}
    {z : Receipt} (clock : n+k = cap) (safe : Safe a t.toNat) (pos : 0 < t.toNat)
    (dir : d.toNat < 4) (path : Mark.run n s = image t a p d h.toNat)
    (fees : Billing s n f g i j l v)
    (ok : rapid t hint k p d h f g i j l v a = some z) :
    Safe z.board t.toNat ∧ Stop s z.e ∧ Billing s z.e z.f z.g z.i z.j z.l z.v := by
  induction k generalizing n a p d h f g i j l v with
  | zero => contradiction
  | succ k ih =>
    rw [rapid] at ok
    split at ok
    · rename_i good
      rw [Option.some.injEq] at ok
      subst z
      obtain ⟨head,tail⟩ := (Bool.and_eq_true _ _).mp good
      have suffix := beq_iff_eq.mp ((Bool.and_eq_true _ _).mp head).1
      have stop : Stop s n := by
        constructor
        · apply fixed_of_ready
          rw [path]
          exact tail_sound tail h.toNat
        · rw [hist,path,suffix]
          rfl
      dsimp only
      rw [show cap - (k+1) = n by omega]
      exact ⟨safe,stop,fees⟩
    split at ok
    · rename_i addr
      split at ok
      · rename_i hi
        let b := a.get p.toNat hi == t
        have nd : (nextDir d b).toNat < 4 := by
          rw [dir_eq dir]; exact Nat.mod_lt _ (by decide)
        have sa : Safe (a.set p.toNat (if b then 0 else t) hi) t.toNat := by
          apply safe.set
          cases b <;> simp
        have go := (mark_run_last s n).trans ((congrArg Mark.step path).trans
          (next_image addr hi dir pos h))
        have seen : hist s (n+1) = ((2*h + if b then 1 else 0)%1048576).toNat := by
          rw [hist,go]; rfl
        exact ih (n:=n+1) (by omega) sa nd go (fees.next clock seen) ok
      · contradiction
    · contradiction

theorem tryBoard_sound {a : ByteArray} {z : Receipt} {j : Nat} {s : Shape}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (found : tryBoard s j.toUInt8 a = some z) :
    Safe z.board j ∧ Stop (seed s) z.e ∧ Billing (seed s) z.e z.f z.g z.i z.j z.l z.v := by
  rw [tryBoard] at found
  split at found
  · rename_i fit
    have eq : j.toUInt8.toNat = j := by simp; omega
    have pos : 0 < j.toUInt8.toNat := by omega
    have h : Safe a (j.toUInt8.toNat-1) := by rw [eq]; exact safe
    have fresh (p : Site) : probe a j.toUInt8 p = false := laminar h pos p
    have initial : Mark.run 0 (seed s) =
        image j.toUInt8 (paint j.toUInt8 s a) 295296 0 1 := by
      apply congrArg (State.mk origin)
      funext q
      rw [probe_paint safe.size fit,fresh]
      simp
    have start : Safe (paint j.toUInt8 s a) j.toUInt8.toNat :=
      (safe.raise (by omega : j-1 ≤ j.toUInt8.toNat)).paint (Nat.le_refl _) s
    obtain ⟨final,finish⟩ := rapid_sound (by simp) start pos (by decide) initial
      ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩ found
    rw [eq] at final
    exact ⟨final,finish⟩
  · contradiction

theorem receipt {s : State} {z : Receipt} (stop : Stop s z.e)
    (paid : Billing s z.e z.f z.g z.i z.j z.l z.v) (late : 20 ≤ z.e)
    {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 10) :
    defects s r z.e = z.price r := by
  have eq : defects s r z.e = score s r z.e := by
    unfold score
    rw [defects_stable _ r (z.e-20) z.e (rewind stop late) (by omega),
        defects_stable _ r (z.e-20) (z.e-9) (rewind stop late) (by omega)]
  rw [eq]
  obtain ⟨a,b,c,d,e,f⟩ := paid
  rcases (show r=5 ∨ r=6 ∨ r=7 ∨ r=8 ∨ r=9 ∨ r=10 by omega) with
    rfl|rfl|rfl|rfl|rfl|rfl
  · exact a
  · exact b
  · exact c
  · exact d
  · exact e
  · exact f

end Langton.Exclusion.Radius.Plus
