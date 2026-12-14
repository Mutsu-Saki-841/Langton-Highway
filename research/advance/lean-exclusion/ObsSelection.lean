import MainPlateau

/-! Coordinatewise selection for any sequence whose individual
    coordinates are bounded. No bound on the whole vector is assumed. -/

namespace Langton.Exclusion.Observation

def Frequent (p : Nat → Prop) := ∀ n, ∃ i, n ≤ i ∧ p i

theorem pick {p : Nat → Prop} (often : Frequent p) (f : Nat → Nat)
    (m : Nat) (bounded : ∀ i, p i → f i ≤ m) :
    ∃ c, Frequent (fun i => p i ∧ f i = c) := by
  induction m generalizing p with
  | zero =>
    refine ⟨0,?_⟩
    intro n
    obtain ⟨i,large,ok⟩ := often n
    exact ⟨i,large,ok,Nat.eq_zero_of_le_zero (bounded i ok)⟩
  | succ m ih =>
    by_cases high : Frequent (fun i => p i ∧ f i = m+1)
    · exact ⟨_,high⟩
    unfold Frequent at high
    obtain ⟨n,excluded⟩ := Classical.not_forall.mp high
    have later : Frequent (fun i => n ≤ i ∧ p i) := by
      intro j
      obtain ⟨i,large,ok⟩ := often (n+j)
      exact ⟨i,by omega,by omega,ok⟩
    have upper (i : Nat) (hi : n ≤ i ∧ p i) : f i ≤ m := by
      have := bounded _ hi.2
      apply Classical.byContradiction
      intro no
      exact excluded ⟨i,hi.1,hi.2,by omega⟩
    obtain ⟨c,more⟩ := ih later upper
    refine ⟨c,?_⟩
    intro j
    obtain ⟨i,large,ok,eq⟩ := more j
    exact ⟨i,large,ok.2,eq⟩

structure Series where
  value : Nat → Nat → Nat
  cap : Nat → Nat
  bounded : ∀ i r, value i r ≤ cap r

structure Stage where
  holds : Nat → Prop
  often : Frequent holds

namespace Series

theorem refineStage (a : Series) (s : Stage) (r : Nat) :
    ∃ c, Frequent (fun i => s.holds i ∧ a.value i r = c) :=
  pick s.often (fun i => a.value i r) (a.cap r) (fun i _ => a.bounded i r)

noncomputable def stage (a : Series) : Nat → Stage
  | 0 => ⟨fun _ => True,fun n => ⟨n,Nat.le_refl n,True.intro⟩⟩
  | r+1 =>
    let s := a.stage r
    ⟨_,Classical.choose_spec (a.refineStage s r)⟩

noncomputable def diagonal (a : Series) (r : Nat) :=
  Classical.choose (a.refineStage (a.stage r) r)

theorem columns (a : Series) (i n : Nat) (h : (a.stage n).holds i) :
    ∀ r, r < n → a.value i r = a.diagonal r := by
  induction n with
  | zero => intros; omega
  | succ n ih =>
    have here : (a.stage n).holds i ∧ a.value i n = a.diagonal n := by
      rw [stage] at h
      exact h
    intro r hr
    by_cases early : r < n
    · exact ih here.1 r early
    · obtain rfl : r = n := by omega
      exact here.2

theorem common (a : Series) (R N : Nat) :
    ∃ k, N ≤ k ∧ ∀ r, r ≤ R → a.value k r = a.diagonal r := by
  obtain ⟨i,hi,t⟩ := (a.stage (R+1)).often N
  exact ⟨i,hi,fun r hr => a.columns i _ t r (by omega)⟩

end Series
end Langton.Exclusion.Observation
