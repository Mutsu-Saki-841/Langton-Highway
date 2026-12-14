import WidePump
import FastCert
import DeepGeometry
import AffinePeriod

/-! The unique stride-ten family in the translated 4 by 4 census.
Uniqueness in the census is a separate finite computation. This file
proves all ten progressions and the single extra initial seed in Lean. -/
namespace Langton.Deep

open Replay Cert

def E (n : Nat) : Nat :=
  [142388,125481,141339,128776,125320,143616,137776,149312,138972,180588][n%10]?.getD 0
  + 6912*(n/10)

def D (n : Nat) : Nat :=
  [61814,52277,61029,53682,51532,61079,58322,64484,58188,81873][n%10]?.getD 0
  + 1324*(n/10)

theorem E_step (n : Nat) : E (n+10) = E n + 6912 := by
  unfold E
  rw [show (n+10)%10 = n%10 by omega]
  omega

theorem D_step (n : Nat) : D (n+10) = D n + 1324 := by
  unfold D
  rw [show (n+10)%10 = n%10 by omega]
  omega

theorem linear (j : Fin 10) (k : Nat) :
    E (index j + k*10) = stop j + k*6912 + 1 ∧
    D (index j + k*10) = spent j + k*1324 + extra j := by
  induction k with
  | zero =>
    have b : ∀ i : Fin 10, E (index i) = stop i + 1 ∧
        D (index i) = spent i + extra i := by decide
    simpa using b j
  | succ k ih =>
    rw [Nat.succ_mul k 10, ← Nat.add_assoc, E_step, D_step]
    omega

theorem cover (n : Nat) : n = 7 ∨ ∃ (j : Fin 10) (k : Nat), n = index j + k*10 := by
  by_cases small : n = 7
  · exact Or.inl small
  right
  refine ⟨⟨n%10,by omega⟩,?_⟩
  unfold index
  by_cases rem : n%10 = 7
  · refine ⟨n/10 - 1, ?_⟩
    simp only [rem, if_true]
    omega
  · refine ⟨n/10, ?_⟩
    simp only [rem, if_false]
    omega

theorem replay (j : Fin 10) (k : Nat) :
    RightAgree 105 (pullState (k*10) (run (stop j+k*6912) (seed (index j+k*10))))
      (data j).introState ∧
    cost illegal (stop j+k*6912) (seed (index j+k*10)) = spent j + k*1324 := by
  have a := pumpRight illegal 10 65 (stop j) (base j) (by decide) (left_start j)
    (right_end j) (white j) (cross_eq j) k
  rw [steps_eq, run_eq, bad_eq, cost_eq, base, seed_shift] at a
  exact a

def Exact (s : State) (e z : Nat) : Prop :=
  StandardFrom s e ∧ (∀ j, StandardFrom s j → e ≤ j) ∧ TotalDefects s z

theorem conclude (s : State) (d m t : Nat) (f : Data)
    (init : s.head.hist = 1) (b : f.ok) (side : f.left = false)
    (g : RightAgree f.cut (pullState d (run m s)) f.introState)
    (v : cost illegal m s = t) : Exact s (m+1) (t+f.charge) := by
  have a := Data.certify b g.1 (by
    intro p hp
    apply g.2
    simp [Data.side,side] at hp
    omega)
  obtain ⟨mismatch,infinite,fee⟩ := a
  simp only [run_pullState,bit_pullState,cost_pullState] at mismatch infinite fee
  refine ⟨⟨f.phase,?_⟩,?_,total_of_cost _ _ (m+105) init ?_⟩
  · intro n
    rw [Nat.add_assoc,Tail.run_add]
    exact infinite n
  · intro j hj
    apply Classical.byContradiction
    intro h
    have hh := standard_period hj m (by omega)
    rw [Tail.run_add m 104] at hh
    exact mismatch hh
  · intro n
    rw [Nat.add_assoc,Tail.cost_add,v,fee]

theorem exact_all (n : Nat) : Exact (seed n) (E n) (D n) := by
  rcases cover n with rfl | ⟨j,k,rfl⟩
  · have f : RightAgree 65 (pullState 0 (run stop7 (seed 7))) data7.introState := by
      rw [pullState_zero,run_7]
      simp only [Data.introState, data7, RightAgree, true_and, implies_true]
    have he : E 7 = stop7 + 1 := by decide
    have hd : D 7 = spent7 + data7.charge := by decide
    rw [he,hd]
    exact conclude _ 0 _ _ data7 rfl certified7 rfl f cost_7
  · rw [(linear j k).1, (linear j k).2]
    exact conclude _ _ _ _ (data j) rfl (certified j) rfl
      (replay j k).1 (replay j k).2

theorem five (n : Nat) :
    FiveBlack (seed n) ∧ Box4x4 (seed n) (boxAnchor n) ∧
    boxRadius (boxAnchor n) = 146+2*n ∧ Exact (seed n) (E n) (D n) := by
  obtain ⟨a,b,c⟩ := seed_geometry n
  exact ⟨a,b,c,exact_all n⟩

theorem exact_stride_E (p b : Nat) :
    (∃ M, ∀ n, M ≤ n → E (n+p) = E n + b) ↔ ∃ k, p=10*k ∧ b=6912*k :=
  affine_onset_iff E E_step (by decide) (by decide) p b

theorem exact_stride_D (p b : Nat) :
    (∃ M, ∀ n, M ≤ n → D (n+p) = D n + b) ↔ ∃ k, p=10*k ∧ b=1324*k :=
  affine_defects_iff D D_step (by decide) (by decide) p b

end Langton.Deep

