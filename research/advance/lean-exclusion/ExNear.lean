import ExTerminal

namespace Langton.Exclusion

def FixedFrom (s : State) (e : Nat) : Prop :=
  ∀ i, bit (run (e+i) s) = letter i

def Prompt (s : State) : Prop := ∃ e ≤ fuel, FixedFrom s e

theorem FixedFrom.standard {s : State} {e : Nat} (h : FixedFrom s e) :
    StandardFrom s e := ⟨0,fun i => by rw [Nat.zero_add]; exact h i⟩

theorem fixed_of_ready {s : State} {n : Nat} (h : Ready (Mark.run n s)) :
    FixedFrom s n := by
  intro i
  rw [← mark_read, mark_add, mark_read]
  exact Guide.forever h i

theorem search_sound {k d hist : Nat} {a : ByteArray} {x y : Int}
    (h : search k x y d hist a) :
    ∃ n ≤ k, Ready (Mark.run n (view x y d hist a)) := by
  induction k generalizing d hist a x y with
  | zero => contradiction
  | succ k ih =>
    rw [search,Bool.or_eq_true] at h
    rcases h with first | more
    · exact ⟨0,Nat.zero_le _,ready_sound (Bool.and_eq_true _ _ |>.mp first).2 hist⟩
    · obtain ⟨addr,next⟩ := Bool.and_eq_true _ _ |>.mp more
      obtain ⟨n,hn,ok⟩ := ih next
      refine ⟨n+1,Nat.succ_le_succ hn,?_⟩
      rw [Mark.run,←step_view addr]
      exact ok

theorem near_sound {s : Shape} (h : near s) : Prompt (seed s) := by
  obtain ⟨fit,ok⟩ := Bool.and_eq_true _ _ |>.mp h
  obtain ⟨e,he,t⟩ := search_sound ok
  rw [seeded fit] at t
  exact ⟨e,he,fixed_of_ready t⟩

end Langton.Exclusion
