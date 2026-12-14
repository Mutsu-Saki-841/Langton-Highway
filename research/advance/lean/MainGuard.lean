import Axis
import Boundary

/-! Logical and counting consequences of the kernel-checked local certificates. -/
namespace Langton.Guard
open Windows

def Sufficient (n : Nat) : Prop :=
  ∀ s : State, (∀ i, atStart (run i s) n) →
    ∃ p, p < 104 ∧ ∀ t, reads s t = letter (p+t)

theorem shorter {s : State} {k r : Nat} (h : atStart s k) (le : r ≤ k) : atStart s r := by
  obtain ⟨p,hp,eq⟩ := h
  exact ⟨p,hp,fun i hi => eq i (by omega)⟩

theorem minimalWindow (n : Nat) : Sufficient n ↔ 14 ≤ n := by
  constructor
  · intro h
    apply Classical.byContradiction
    intro hs
    obtain ⟨p,hp,eq⟩ := h axisBoard (fun i => shorter (allThirteen i) (by omega))
    apply oneMissing
    refine ⟨(p+21)%104,by omega,?_⟩
    intro i _
    rw [reads,← run_split,turnPhase,Nat.add_assoc]
    exact eq _
  · exact fun le s h => fromHere s (fun i => shorter (h i) le)

def total (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | k+1 => total f k + f k

theorem nextTotal (f : Nat → Nat) (n : Nat) : total f (n+1) = total f n + f n := rfl

theorem monotone (f g : Nat → Nat) (n : Nat) (h : ∀ i, i < n → f i ≤ g i) :
    total f n ≤ total g n := by
  induction n with
  | zero => exact Nat.le_refl 0
  | succ n ih =>
    rw [total,total]
    exact Nat.add_le_add (ih (fun i hi => h i (by omega))) (h _ (by omega))

theorem split (f : Nat → Nat) (n m : Nat) :
    total f (n+m) = total f n + total (fun j => f (n+j)) m := by
  induction m with
  | zero => simp [total]
  | succ m ih =>
    rw [← Nat.add_assoc,total,ih,nextTotal _ m,Nat.add_assoc]

theorem fit (f : Nat → Nat) (i k n : Nat) (h : i+k ≤ n) :
    total (fun t => f (i+t)) k ≤ total f n := by
  have a := split f (i+k) (n-(i+k))
  rw [Nat.add_sub_of_le h,split f i k] at a
  omega

theorem eachWindow (f : Nat → Nat) (m n N : Nat)
    (cover : ∀ i, i < m → i+n ≤ N) :
    total (fun i => total (fun j => f (i+j)) n) m ≤ n * total f N := by
  induction n with
  | zero =>
    simp only [Nat.zero_mul,total]
    clear cover
    induction m <;> simp_all [total]
  | succ n ih =>
    have u := ih (by intro i hi; have := cover i hi; omega)
    let g := fun i => total (fun j => f (i+j)) n
    let d := fun i => f (n+i)
    have sum : total (fun i => total (fun j => f (i+j)) (n+1)) m = total g m + total d m := by
      suffices se : ∀ k, total (fun i => total (fun j => f (i+j)) (n+1)) k = total g k + total d k from se m
      intro k
      induction k with
      | zero => rfl
      | succ k e =>
        rw [nextTotal _ k,e,nextTotal g k,nextTotal d k]
        change _ + (g k + f (k+n)) = _
        rw [Nat.add_comm k n]
        unfold d
        omega
    rw [sum,Nat.succ_mul]
    apply Nat.add_le_add u
    by_cases zero : m=0
    · subst m; exact Nat.zero_le _
    exact fit f n m N (by have := cover (m-1) (by omega); omega)

open Classical in
noncomputable def charge (s : State) (r i : Nat) : Nat :=
  if atStart (run i s) r then 0 else 1

/-- Number of defective starts among positions 0,...,n-1 of an infinite read. -/
noncomputable def number (s : State) (r n : Nat) := total (charge s r) n

theorem coarseBound (s : State) (r n : Nat) (hr : 21 ≤ r) :
    number s r n ≤ (r+59) * number s 14 (n+r+58) := by
  apply Nat.le_trans _ (eachWindow (charge s 14) n (r+59) (n+r+58) (by intros; omega))
  apply monotone
  intro i _
  by_cases zero : total (fun j => charge s 14 (i+j)) (r+59) = 0
  · have h : ∀ j, j < r+59 → atStart (run j (run i s)) 14 := by
      intro j lt
      have y := fit (fun k => charge s 14 (i+k)) j 1 (r+59) lt
      rw [zero] at y
      rw [← run_split]
      simpa [total,charge] using y
    have h' := uniformLocal (run i s) r hr h
    simp [charge,h']
  · have b : charge s r i ≤ 1 := by unfold charge; split <;> decide
    omega

#print axioms sharpForward
#print axioms minimalWindow
#print axioms coarseBound

end Langton.Guard
