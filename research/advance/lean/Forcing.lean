import Collision

/-! Consequences of the local test. In particular there is no restriction
on the initial tape when the 14-letter condition holds everywhere. -/
namespace Langton.Guard
open Windows

theorem agrees (b : Nat → Nat) (hb : ∀ i, b i ≤ 1) (j n : Nat) :
    pack b n = code j n ↔ ∀ t, t < n → b t = letter (j+t) :=
  pack_eq _ _ hb (fun _ => letter_bound _) n

theorem localGuard (s : State)
    (h : ∀ i, i < 80 → atStart (run i s) 14) :
    atStart s 21 := by
  let b := reads s
  have hb : ∀ i, b i ≤ 1 := fun i => bit_bound _
  have hh : ∀ i, i < 80 → legal (fun j => b (i+j)) 14 := by
    intro i hi
    simpa only [atStart, b, reads, run_split] using h i hi
  obtain ⟨j,hj,H⟩ := h 0 (by omega)
  have eq : pack b 14 = code j 14 := (agrees b hb j _).mpr H
  have good : finish (pack b 21) = true :=
    follow b hb finish 14 7 (by decide) (fun i _ hi => hh i (by omega)) (by
      rw [eq]
      exact first ⟨j,hj⟩)
  rcases Bool.or_eq_true_iff.mp good with yes|no
  · unfold accept21 at yes
    obtain ⟨bound,value⟩ := of_decide_eq_true yes
    exact ⟨_,bound,(agrees _ hb _ _).mp value.symm⟩
  · have mem := List.mem_of_elem_eq_true no
    have reject : bad93 (pack b 93) = true :=
      follow b hb bad93 21 72 (by decide) (fun i _ hi => hh i (by omega)) (List.all_eq_true.mp rest _ mem)
    exact False.elim (Bool.noConfusion ((excludes s).symm.trans reject))

theorem turnPhase (j t : Nat) : letter (j%104+t) = letter (j+t) := by
  unfold letter
  rw [Nat.mod_add_mod]

theorem uniquePhase {p q : Nat} (hp : p < 104) (hq : q < 104)
    (h : ∀ i, i < 20 → letter (p+i) = letter (q+i)) :
    p = q := by
  have w : code p 20 = code q 20 := (agrees _ (fun _ => letter_bound _) q _).mpr h
  have v := phase20 ⟨p,hp⟩
  change phase (code p 20) = p at v
  rw [w] at v
  exact v.symm.trans (phase20 ⟨q,hq⟩)

theorem extend (s : State) (p n : Nat) (hbase : ∀ i, i < 21 → reads s i = letter (p+i))
    (all : ∀ i, i ≤ n → atStart (run i s) 21) :
    ∀ t, t < 21+n → reads s t = letter (p+t) := by
  induction n with
  | zero => exact hbase
  | succ n ih =>
    have earlier := ih (fun i hi => all i (by omega))
    obtain ⟨q,bound,H⟩ := all (n+1) (by omega)
    have hy : ∀ i, i < 21 → reads s (n+1+i) = letter (q+i) := by
      intro i hi
      rw [reads, run_split]
      exact H i hi
    have eq : (p+(n+1))%104 = q := by
      apply uniquePhase (by omega) bound
      intro i hi
      rw [turnPhase, Nat.add_assoc,← earlier _ (by omega),hy _ (by omega)]
    intro t ht
    by_cases he : t < 21+n
    · exact earlier t he
    rw [show t=n+1+20 by omega,hy _ (by omega),← eq,turnPhase,Nat.add_assoc]

theorem fromHere (s : State)
    (h : ∀ i, atStart (run i s) 14) :
    ∃ p, p < 104 ∧ ∀ t, reads s t = letter (p+t) := by
  have H : ∀ i, atStart (run i s) 21 := by
    intro i
    apply localGuard
    intro t _
    rw [← run_split]
    exact h _
  obtain ⟨p,hp,h0⟩ := H 0
  exact ⟨p,hp,fun t => extend s p t h0 (fun i _ => H i) t (by omega)⟩

theorem uniformLocal (s : State) (r : Nat) (hr : 21 ≤ r)
    (h : ∀ i, i < r+59 → atStart (run i s) 14) :
    atStart s r := by
  have H : ∀ i, i ≤ r-21 → atStart (run i s) 21 := by
    intro i hi
    apply localGuard
    intro t ht
    rw [← run_split]
    exact h _ (by omega)
  obtain ⟨p,hp,h0⟩ := H 0 (by omega)
  exact ⟨p,hp,fun t ht => extend s p (r-21) h0 H t (by omega)⟩

#print axioms localGuard
#print axioms fromHere
#print axioms uniformLocal

end Langton.Guard
