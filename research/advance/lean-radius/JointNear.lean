import JointSweep

namespace Langton.Exclusion.Radius.Joint
open Fast

theorem trial_sound {s : Shape} {v : Site} {j : Nat} {a out : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (found : trial s v j.toUInt8 a = some out) :
    Safe out j ∧ Qualified (seed s) v := by
  rw [trial] at found
  split at found
  · rename_i both
    obtain ⟨fit,small⟩ := (Bool.and_eq_true _ _).mp both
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
    have amount : threshold v ≤ tally (seed s) 0 + (threshold v).toUInt32.toNat := by
      have := of_decide_eq_true small
      simp; omega
    obtain ⟨final,answer⟩ := sweep_sound (by simp) start pos (by decide) initial amount found
    rw [eq] at final
    exact ⟨final,answer⟩
  · contradiction

theorem batch_sound {s : Shape} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch s ps j a) : ∀ p ∈ ps, Qualified (seed (translates s p)) p := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,verified⟩ := trial_sound safe low high found
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · exact verified
      split at done
      · exact ih (j:=1) virgin (by decide) (by decide) done q hq
      · exact ih (j:=j+1) next (by omega) (by omega) done q hq

theorem near_sound {s : Shape} (done : near s) :
    ∀ p ∈ direct s, Qualified (seed (translates s p)) p :=
  batch_sound (j:=1) virgin (by decide) (by decide) done

end Langton.Exclusion.Radius.Joint
