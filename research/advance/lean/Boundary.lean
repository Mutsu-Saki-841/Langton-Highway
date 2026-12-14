import Tracks

namespace Langton.Guard
open Windows
set_option maxRecDepth 20000
set_option maxHeartbeats 50000000

def sample (i : Nat) : Nat := (0x90f42cf30cb6b0d861a1784 / 2^(91-i))%2

def points : List Point :=
  [(-5,3),(-5,4),(-4,0),(-4,1),(-4,2),(-4,5),(-3,1),(-3,3),(-3,4),(-3,5),
   (-2,1),(-2,4),(-1,2),(-1,4),(0,0),(0,1),(0,4)]
def board : Tape := fun q => points.contains q
def seed : State := ⟨origin,board⟩

theorem check92 : ∀ i : Fin 92,
    predicted sample board i (walk sample 0 i).1 = decide (sample i = 1) := by decide

theorem word92 (i : Nat) (hi : i < 92) : reads seed i = sample i := by
  apply trackRead seed (0,0) board (fun _ => True) sample _ 92 _ i hi
  · exact ⟨rfl,rfl,by intro q _; simp [seed,add]⟩
  · exact fun k hk => ⟨True.intro,check92 ⟨k,hk⟩,by unfold sample; omega⟩

def phase92 (i : Nat) := if i < 7 then i+41 else (i+56)%104

theorem almost (i : Nat) (hi : i < 79) : atStart (run i seed) 14 := by
  have h : ∀ j : Fin 79, ∀ k : Fin 14,
      sample (j.val+k.val) = letter (phase92 j.val+k.val) := by decide
  refine ⟨phase92 i,by unfold phase92; split <;> omega,?_⟩
  intro k hk
  rw [reads,← run_split]
  change reads seed (i+k) = _
  rw [word92 _ (by omega)]
  exact h ⟨i,hi⟩ ⟨k,hk⟩

theorem fails : ¬ atStart seed 21 := by
  have h : ∀ j : Fin 104, code j 21 ≠ 1187461 := by decide
  have w : pack sample 21 = 1187461 := by decide
  rintro ⟨j,bound,eq⟩
  apply h ⟨j,bound⟩
  exact ((agrees sample (fun i => by unfold sample; omega) j 21).mpr (by
    intro i hi
    rw [← word92 i (by omega),eq _ hi])).symm.trans w

/-- Exactly 80 successive 14-letter tests (a 93-letter observation) are needed
for the first 21 letters. The lower witness is an explicit finite seed. -/
theorem sharpForward (k : Nat) :
    (∀ s : State, (∀ i, i < k → atStart (run i s) 14) → atStart s 21) ↔ 80 ≤ k := by
  constructor
  · intro H
    apply Classical.byContradiction
    intro lt
    exact fails (H seed (fun i hi => almost i (by omega)))
  · intro hk s h
    exact localGuard s (fun i hi => h i (by omega))

#print axioms sharpForward
end Langton.Guard
