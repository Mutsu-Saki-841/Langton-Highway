import Std

/-!
Classify all eventual constant-increment laws of the onset and defect sequences.
Agreement on a tail already forces agreement at every nonnegative index.
-/
namespace Langton

private theorem repeat_gain (f : Nat → Nat) {r a : Nat}
    (rule : ∀ n, f (n+r) = f n+a) (n k : Nat) :
    f (n+r*k) = f n + a*k := by
  induction k with
  | zero => simp
  | succ k ih => rw [Nat.mul_succ, Nat.mul_succ, ← Nat.add_assoc, rule, ih, Nat.add_assoc]

private theorem extend_gain (f : Nat → Nat) {a p b : Nat}
    (rule : ∀ n, f (n+10) = f n+a)
    (evt : ∃ M, ∀ n, M ≤ n → f (n+p) = f n+b) :
    (∀ n, f (n+p) = f n+b) ∧ a*p = 10*b := by
  obtain ⟨M, tail⟩ := evt
  have all : ∀ n, f (n+p) = f n+b := by
    intro n
    have z := tail (n+10*M) (by omega)
    rw [show n+10*M+p = n+p+10*M by omega, repeat_gain f rule, repeat_gain f rule] at z
    omega
  refine ⟨all, ?_⟩
  have x := repeat_gain f rule 0 p
  have y := repeat_gain f all 0 10
  rw [Nat.mul_comm p 10, Nat.mul_comm b 10] at y
  omega

private theorem multiples_work (f : Nat → Nat) {a p b : Nat}
    (rule : ∀ n, f (n+10) = f n+a)
    (h : ∃ k, p = 10*k ∧ b = a*k) :
    ∃ M, ∀ n, M ≤ n → f (n+p) = f n+b := by
  obtain ⟨k,rfl,rfl⟩ := h
  exact ⟨0, fun n _ => repeat_gain f rule n k⟩

theorem affine_onset_iff (f : Nat → Nat)
    (rule : ∀ n, f (n+10) = f n+6912)
    (h0 : f 0 = 142388) (h5 : f 5 = 143616) (p b : Nat) :
    (∃ M, ∀ n, M ≤ n → f (n+p) = f n+b) ↔
    ∃ k, p = 10*k ∧ b = 6912*k := by
  refine ⟨?_, multiples_work f rule⟩
  intro he
  obtain ⟨all, avg⟩ := extend_gain f rule he
  by_cases hp : p % 10 = 0
  · exact ⟨p/10, by omega, by omega⟩
  · have eq : p = 5 + 10*(p/10) := by omega
    have h := all 0
    rw [Nat.zero_add, eq, repeat_gain f rule] at h
    omega

theorem affine_defects_iff (f : Nat → Nat)
    (rule : ∀ n, f (n+10) = f n+1324)
    (h0 : f 0 = 61814) (h5 : f 5 = 61079) (p b : Nat) :
    (∃ M, ∀ n, M ≤ n → f (n+p) = f n+b) ↔
    ∃ k, p = 10*k ∧ b = 1324*k := by
  refine ⟨?_, multiples_work f rule⟩
  intro he
  obtain ⟨all, avg⟩ := extend_gain f rule he
  by_cases hp : p % 10 = 0
  · exact ⟨p/10, by omega, by omega⟩
  · have eq : p = 5 + 10*(p/10) := by omega
    have h := all 0
    rw [Nat.zero_add, eq, repeat_gain f rule] at h
    omega

/-- The five-letter gain 63 is coprime to the shift 10. The average
therefore determines all possible shifts without any initial-value test. -/
theorem affine_five_iff (f : Nat → Nat)
    (rule : ∀ n, f (n+10) = f n+63) (p b : Nat) :
    (∃ M, ∀ n, M ≤ n → f (n+p) = f n+b) ↔
    ∃ k, p = 10*k ∧ b = 63*k := by
  refine ⟨?_,multiples_work f rule⟩
  intro h
  have avg := (extend_gain f rule h).2
  exact ⟨p/10,by omega,by omega⟩

theorem affine_five_all_iff (f : Nat → Nat)
    (rule : ∀ n, f (n+10) = f n+63) (p b : Nat) :
    (∀ n, f (n+p) = f n+b) ↔ ∃ k, p = 10*k ∧ b = 63*k := by
  rw [← affine_five_iff f rule p b]
  exact ⟨fun h => ⟨0, fun n _ => h n⟩, fun h => (extend_gain f rule h).1⟩

end Langton
