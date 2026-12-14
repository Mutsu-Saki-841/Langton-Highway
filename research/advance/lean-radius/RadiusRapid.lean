import RadiusWords

/-! Soundness of the timestamped quick pass. Exact costs persist
    through a second replay, used only when needed. -/

namespace Langton.Exclusion.Radius
open Fast Cost

theorem scores_next {s n k} {f g z : UInt32} (clock : n+(k+1) = cap)
    (seen : hist s (n+1) = z.toNat)
    (fees : score s 5 n = f.toNat ∧ score s 10 n = g.toNat) :
    let w := if k ≤ cap-10 then coin z else 0
    score s 5 (n+1) = (f+w/2).toNat ∧ score s 10 (n+1) = (g+w%2).toNat := by
  dsimp only
  have x := score_le s 5 n
  have y := score_le s 10 n
  have c := small5 z.toNat
  have c' := small10 z.toNat
  rw [(progress s n).1,(progress s n).2,seen,fees.1,fees.2]
  by_cases late : 9 ≤ n
  · have ok : k ≤ cap-10 := by omega
    simp only [if_pos ok,if_pos late,UInt32.toNat_add,(coin_split z).1,(coin_split z).2]
    unfold cap at clock
    omega
  · have no : ¬ k ≤ cap-10 := by unfold cap at *; omega
    simp [no,late]

theorem rapid_sound {s : State} {n k hint : Nat} {t : UInt8} {a : ByteArray} {p d h f g : UInt32}
    {z : Radius.Result} (clock : n+k = cap) (safe : Safe a t.toNat) (pos : 0 < t.toNat)
    (dir : d.toNat < 4) (path : Mark.run n s = image t a p d h.toNat)
    (fees : score s 5 n = f.toNat ∧ score s 10 n = g.toNat)
    (ok : rapid t hint k p d h f g a = some z) :
    Safe z.2.2.2 t.toNat ∧ z.1 ≤ cap ∧ Stop s z.1 ∧
      End s z.1 z.2.1.toNat z.2.2.1.toNat := by
  induction k generalizing n a p d h f g with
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
      refine ⟨safe,by omega,stop,?_⟩
      have endAt := stop.result
      rw [fees.1,fees.2] at endAt
      exact endAt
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
        exact ih (n:=n+1) (by omega) sa nd go (scores_next clock seen fees) ok
      · contradiction
    · contradiction

theorem tryBoard_sound {a : ByteArray} {z : Radius.Result} {j : Nat} {s : Shape}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (found : tryBoard s j.toUInt8 a = some z) :
    Safe z.2.2.2 j ∧ fits s ∧ z.1 ≤ cap ∧ Stop (seed s) z.1 ∧
      End (seed s) z.1 z.2.1.toNat z.2.2.1.toNat := by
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
      ⟨rfl,rfl⟩ found
    rw [eq] at final
    exact ⟨final,fit,finish⟩
  · contradiction

end Langton.Exclusion.Radius
