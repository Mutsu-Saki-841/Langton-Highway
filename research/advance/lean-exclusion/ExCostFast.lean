import ExCostRate

/-! The packed finite walk also computes the two exact statistics.
    The deadline and first-contact hints never certify termination. -/

namespace Langton.Exclusion.Cost
open Fast

def bounded (s : State) : Prop :=
  ∀ q, s.tape q = true → fitting q.1 q.2 = true

structure Local (s : State) (f g : Nat) : Prop where
  sites : bounded s
  endAt : ∃ e ≤ limit, End s e f g

theorem hist_update (h : UInt32) (b : Bool) :
    ((2*h + if b then 1 else 0)%1048576).toNat =
      (2*h.toNat + if b then 1 else 0)%1048576 := by
  cases b <;> simp [UInt32.toNat_add,UInt32.toNat_mod,UInt32.toNat_mul] <;> omega

theorem next_image {a : ByteArray} {p d : UInt32} {t : UInt8}
    (inner : inside p) (hi : p.toNat < a.size) (dir : d.toNat < 4)
    (pos : 0 < t.toNat) (h : UInt32) :
    let b := a.get p.toNat hi == t
    let u := nextDir d b
    let new := a.set p.toNat (if b then 0 else t) hi
    Mark.step (image t a p d h.toNat) =
      image t new (move p u) u ((2*h + if b then 1 else 0)%1048576).toNat := by
  dsimp only
  let b := a.get p.toNat hi == t
  have dv : (nextDir d b).toNat < 4 := by
    rw [dir_eq dir]; exact Nat.mod_lt _ (by decide)
  apply (State.mk.injEq ..).mpr
  constructor
  · unfold b at dv
    simp only [Mark.nextHead,observer _ _ inner hi,hist_update,move_eq inner dv,dir_eq dir]
    rfl
  · exact congrArg State.tape (step_image inner hi dir pos h.toNat)

theorem score_le (s : State) (r n : Nat) : score s r n ≤ n := by
  unfold score Motif.defects
  exact Nat.le_trans (List.length_filter_le ..) (by simp)

theorem coin_split (u : UInt32) :
    (coin u/2).toNat = f5 u.toNat ∧ (coin u%2).toNat = f10 u.toNat := by
  have := small10 u.toNat
  simp [UInt32.toNat_div,UInt32.toNat_mod,coin_ok]
  omega

theorem scores_next {s n k} {f g z : UInt32} (clock : n+(k+1) = limit)
    (seen : hist s (n+1) = z.toNat)
    (fees : score s 5 n = f.toNat ∧ score s 10 n = g.toNat) :
    let w := if k ≤ limit-10 then coin z else 0
    score s 5 (n+1) = (f+w/2).toNat ∧ score s 10 (n+1) = (g+w%2).toNat := by
  dsimp only
  have x := score_le s 5 n
  have y := score_le s 10 n
  have c := small5 z.toNat
  have c' := small10 z.toNat
  rw [(progress s n).1,(progress s n).2,seen,fees.1,fees.2]
  by_cases late : 9 ≤ n
  · have ok : k ≤ limit-10 := by omega
    simp only [if_pos ok,if_pos late,UInt32.toNat_add,(coin_split z).1,(coin_split z).2]
    unfold limit at clock
    omega
  · have no : ¬ k ≤ limit-10 := by unfold limit at *; omega
    simp [no,late]

theorem search_sound {s : State} {n k hint : Nat} {t : UInt8} {a : ByteArray} {p d h f g : UInt32}
    {z : Result} (clock : n+k = limit) (safe : Safe a t.toNat) (pos : 0 < t.toNat)
    (dir : d.toNat < 4) (path : Mark.run n s = image t a p d h.toNat)
    (fees : score s 5 n = f.toNat ∧ score s 10 n = g.toNat)
    (ok : search t hint k p d h f g a = some z) :
    Safe z.2.2 t.toNat ∧ ∃ e ≤ limit, End s e z.1.toNat z.2.1.toNat := by
  induction k generalizing n a p d h f g with
  | zero => contradiction
  | succ k ih =>
    rw [search] at ok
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
      refine ⟨safe,n,by omega,?_⟩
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

theorem trial_sound {a : ByteArray} {z : Result} {j : Nat} {s : Shape}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (found : trial s j.toUInt8 a = some z) :
    Safe z.2.2 j ∧ Local (seed s) z.1.toNat z.2.1.toNat := by
  rw [trial] at found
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
    obtain ⟨final,finish⟩ := search_sound (by simp) start pos (by decide) initial
      ⟨rfl,rfl⟩ found
    rw [eq] at final
    exact ⟨final,fun q black => List.all_eq_true.mp fit q (seed_support black),finish⟩
  · contradiction

theorem single_sound {cells : Shape} {f g : Nat} (ok : single cells = some (f,g)) :
    Local (seed cells) f g := by
  rw [single,Option.map_eq_some_iff] at ok
  obtain ⟨z,found,eq⟩ := ok
  simp only [Prod.mk.injEq] at eq
  rw [←eq.1,←eq.2]
  exact (trial_sound (j:=1) virgin (by decide) (by decide) found).2

def Accepted (box : Bool) (cells : Shape) : Prop :=
  ∃ f g, Local (seed cells) f g ∧ accept box cells f g

theorem batch_sound {s : Shape} {box : Bool} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch s box ps j a) : ∀ p ∈ ps, Accepted box (translates s p) := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,first⟩ := trial_sound safe low high found
      obtain ⟨good,rest⟩ := (Bool.and_eq_true _ _).mp done
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · exact ⟨_,_,first,good⟩
      · split at rest
        · exact ih (j:=1) virgin (by decide) (by decide) rest q hq
        · exact ih (j:=j+1) next (by omega) (by omega) rest q hq

theorem near_sound {s : Shape} (done : near s) :
    ∀ p ∈ direct s, Accepted (square s) (translates s p) :=
  batch_sound (j:=1) virgin (by decide) (by decide) done

end Langton.Exclusion.Cost
