import ExFastTail
import ExNear

/-! Soundness of the batched, fixed-width replay. The comparison with
    previous colour stamps and the entry certificate are exact. -/

namespace Langton.Exclusion.Fast

theorem find_sound {t : UInt8} {hint k : Nat} {p d h : UInt32} {a b : ByteArray}
    (safe : Safe a t.toNat) (pos : 0 < t.toNat) (dir : d.toNat < 4)
    (found : find t hint k p d h a = some b) :
    Safe b t.toNat ∧ ∀ hist, ∃ e ≤ k, Ready (run e (image t a p d hist)) := by
  induction k generalizing p d h a with
  | zero => contradiction
  | succ k ih =>
    rw [find] at found
    split at found
    · rename_i ok
      rw [Option.some.injEq] at found
      subst b
      exact ⟨safe,fun hist => ⟨0,Nat.zero_le _,tail_sound
        (Bool.and_eq_true _ _ |>.mp ok).2 hist⟩⟩
    split at found
    · rename_i inside
      split at found
      · rename_i size
        let col := a.get p.toNat size == t
        have nxt : (nextDir d col).toNat < 4 := by
          rw [dir_eq dir]; exact Nat.mod_lt _ (by decide)
        have st : Safe (a.set p.toNat (if col then 0 else t) size) t.toNat := by
          apply safe.set
          cases col <;> simp
        obtain ⟨final,entry⟩ := ih st nxt found
        refine ⟨final,?_⟩
        intro hist
        obtain ⟨e,he,ok⟩ := entry (remember hist (if col then 1 else 0))
        refine ⟨e+1,Nat.succ_le_succ he,?_⟩
        rw [run,step_image inside size dir pos]
        exact ok
      · contradiction
    · contradiction

theorem trial_sound {a b : ByteArray} {j : Nat} {s : Shape}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (found : trial s j.toUInt8 a = some b) : Safe b j ∧ Prompt (seed s) := by
  rw [trial] at found
  split at found
  · rename_i fit
    have eq : j.toUInt8.toNat = j := by simp; omega
    have pos : 0 < j.toUInt8.toNat := by omega
    have h : Safe a (j.toUInt8.toNat-1) := by rw [eq]; exact safe
    have fresh (p : Site) : probe a j.toUInt8 p = false := laminar h pos p
    have initial : image j.toUInt8 (paint j.toUInt8 s a) 295296 0 1 = seed s := by
      apply congrArg (State.mk origin)
      funext q
      rw [probe_paint safe.size fit,fresh]
      simp
    have start : Safe (paint j.toUInt8 s a) j.toUInt8.toNat :=
      (safe.raise (by omega : j-1 ≤ j.toUInt8.toNat)).paint (Nat.le_refl _) s
    obtain ⟨bound,runOK⟩ := find_sound start pos (by decide) found
    rw [eq] at bound
    obtain ⟨e,he,ready⟩ := runOK 1
    rw [initial] at ready
    refine ⟨bound,e,he,?_⟩
    intro i
    rw [Windows.run_split]
    exact Guide.forever ready i
  · contradiction

theorem batch_sound {s : Shape} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch s ps j a) :
    ∀ p ∈ ps, Prompt (seed (translates s p)) := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i b found
      obtain ⟨next,first⟩ := trial_sound safe low high found
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · exact first
      · split at done
        · exact ih (j:=1) virgin (by decide) (by decide) done q hq
        · exact ih (j:=j+1) next (by omega) (by omega) done q hq

theorem checked_sound {s : Shape} (ok : checked s) :
    ∀ p ∈ direct s, Prompt (seed (translates s p)) :=
  batch_sound (j:=1) virgin (by decide) (by decide) ok

end Langton.Exclusion.Fast
