import JointNearKernel
import RadiusWords

/-! A direct position is used only when the requested budget and
    radius allow it. The stopping test can therefore discharge the
    estimate either by entry or by a prefix lower bound on N₅. -/

namespace Langton.Exclusion.Radius.Joint
open Fast Motif
open Cost (hist next_image)

def Qualified (s : State) (p : Site) : Prop :=
  (∃ e ≤ 300183, StandardFrom s e) ∨ (∃ m, 63*radius p ≤ 20*defects s 5 m)

def tally (s : State) (n : Nat) := min n 4 + defects s 5 (n-4)

theorem packed5 (s : State) (i : Nat) :
    hist s (i+5)%32 = block s 5 i := by
  have aux (n : Nat) : hist s (i+n)%32 = (2^n * hist s i + block s n i) % 32 := by
    induction n with
    | zero => simp [block,Windows.pack]
    | succ n ih =>
      rw [show i+n.succ = i+n+1 by omega,Cost.hist_step,Nat.pow_succ,Nat.mul_comm (2^n) 2,
        Nat.mul_assoc,block,Windows.pack_succ]
      unfold block at ih
      omega
  have a := aux 5
  have b : block s 5 i < 2^5 := Windows.pack_bound _ (fun _ => Windows.bit_bound _) _
  rw [show (2:Nat)^5 = 32 from rfl] at a b
  omega

theorem progress {s : State} {n : Nat} {z left : UInt32}
    (seen : hist s (n+1) = z.toNat) (positive : ¬left == 0) :
    tally s n + left.toNat ≤
      tally s (n+1) + (if z%32 == 10 then left-1 else left).toNat := by
  have le : 0 < left.toNat := by
    rw [beq_iff_eq] at positive
    exact Nat.pos_of_ne_zero (fun eq => positive (UInt32.toNat_inj.mp eq))
  have dec : (left-1).toNat = left.toNat - 1 := by
    rw [UInt32.toNat_sub,show UInt32.toNat 1 = 1 by decide]
    have := left.toNat_lt
    omega
  unfold tally
  by_cases active : 4 ≤ n
  · rw [show n+1-4=n-4+1 by omega,Cost.defects_add]
    by_cases ok : z%32 == 10
    · rw [if_pos ok]
      have read : block s 5 (n-4) = 10 := by
        rw [←packed5,show n-4+5 = n+1 by omega,seen]
        have z := congrArg UInt32.toNat (beq_iff_eq.mp ok)
        simpa [UInt32.toNat_mod] using z
      have bad := hit_missing s 5 (n-4) (by decide) (decide_eq_true read)
      rw [if_pos bad,dec]
      omega
    · rw [if_neg ok]; split <;> omega
  · rw [show n+1-4=0 by omega,show n-4=0 by omega]
    split <;> omega

theorem sweep_sound {s : State} {v : Site} {n k hint : Nat}
    {t : UInt8} {a out : ByteArray} {p d h left : UInt32}
    (clock : n+k = deadline) (safe : Safe a t.toNat) (pos : 0 < t.toNat)
    (dir : d.toNat < 4) (path : Mark.run n s = image t a p d h.toNat)
    (cost : threshold v ≤ tally s n + left.toNat)
    (ok : sweep t hint k p d h left a = some out) :
    Safe out t.toNat ∧ Qualified s v := by
  induction k generalizing n a p d h left with
  | zero => contradiction
  | succ k ih =>
    rw [sweep] at ok
    split at ok
    · rename_i good
      rw [Option.some.injEq] at ok
      subst out
      refine ⟨safe,?_⟩
      rcases (Bool.or_eq_true _ _).mp good with complete | ready
      · refine Or.inr ⟨n-4,?_⟩
        rw [beq_iff_eq] at complete
        rw [complete,show UInt32.toNat 0 = 0 by decide] at cost
        unfold threshold tally at cost
        omega
      · have tail := ((Bool.and_eq_true _ _).mp ready).2
        refine Or.inl ⟨n,by unfold deadline at clock; omega,?_⟩
        apply FixedFrom.standard
        apply fixed_of_ready
        rw [path]; exact tail_sound tail h.toNat
    rename_i no
    have positive : ¬left == 0 := fun eq => no ((Bool.or_eq_true _ _).mpr (Or.inl eq))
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
        exact ih (n:=n+1) (by omega) sa nd go (Nat.le_trans cost (progress seen positive)) ok
      · contradiction
    · contradiction

end Langton.Exclusion.Radius.Joint
