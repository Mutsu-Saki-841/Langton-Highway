import ReplayWindows
import Pump
import ReplayGeometry
import Tail

/-!
A connected 3 by 4 witness with arbitrarily many length-ten defects.
Only finite facts about one seed and one terminal tile use native evaluation.
The strip iteration, infinite continuation and earliest-onset arguments
are uniform in the natural-number parameter k.
-/

namespace Langton

def family (k : Nat) := shiftSeed k seed1176
def onset (k : Nat) := 22875 + 220*k
def exceptions (k : Nat) := 10308 + 47*k

/-- From E onward every read matches one cyclic phase of the standard word. -/
def StandardFrom (s : State) (E : Nat) : Prop :=
  ∃ phase, ∀ t : Nat, bit (run (E+t) s) = letter (phase+t)

theorem standard_period {a : State} {E : Nat} (hp : StandardFrom a E)
    (i : Nat) (hi : E ≤ i) :
    bit (run i a) = bit (run (i+104) a) := by
  obtain ⟨p, f⟩ := hp
  obtain ⟨t, rfl⟩ := Nat.exists_eq_add_of_le hi
  rw [f, Nat.add_assoc E, f, ← Nat.add_assoc, letter_period]

theorem seven_prefix (k : Nat) :
    LeftAgree 22 (run (22874+220*k) (family k)) end1176 ∧
    cost illegal (22874+220*k) (family k) = 10301+47*k := by
  have low₀ : low 22 seed1176.head = true := by decide
  have low₁ : low 22 (run 22874 seed1176).head = true := by rw [replay1176_run]; decide
  have a := pump illegal 22 22874 seed1176 low₀ low₁ replay1176_white replay1176_cross k
  rw [replay1176_steps, replay1176_run, replay1176_bad, replay1176_cost,
      Nat.mul_comm k 220, Nat.mul_comm k 47] at a
  exact a

theorem seven_reads (k t : Nat) :
    bit (run (onset k+t) (family k)) = letter (99+t) := by
  have t₀ : onset k+t = (22874+220*k)+(1+t) := by unfold onset; omega
  rw [t₀, Tail.run_add]
  exact Tail.infinite (seven_prefix k).1 t

theorem seven_first (k : Nat) :
    StandardFrom (family k) (onset k) ∧
    ∀ j, StandardFrom (family k) j → onset k ≤ j := by
  refine ⟨⟨99, seven_reads k⟩, ?_⟩
  intro j ok
  apply Classical.byContradiction
  intro h
  have hj : j ≤ 22874+220*k := by unfold onset at h; omega
  have same := standard_period ok _ hj
  rw [Tail.run_add (22874+220*k) 104] at same
  exact Tail.mismatch (seven_prefix k).1 same

/-- The count is final once this many steps have run. -/
theorem seven_cost (k t : Nat) :
    cost illegal (onset k + 104 + t) (family k) = exceptions k := by
  have t₀ : onset k + 104 + t = (22874+220*k)+(105+t) := by unfold onset; omega
  obtain ⟨a,b⟩ := seven_prefix k
  rw [t₀, Tail.cost_add, b, Tail.zero_more a]
  unfold exceptions
  omega

theorem seven (k : Nat) :
    SevenBlack (family k) ∧ FourConnected (family k) ∧ Box3x4 (family k) ∧
    StandardFrom (family k) (onset k) ∧
    (∀ j, StandardFrom (family k) j → onset k ≤ j) ∧
    (∀ t, cost illegal (onset k + 104 + t) (family k) = exceptions k) := by
  obtain ⟨x,y,z⟩ := seed1176_geometry k
  exact ⟨x,y,z,(seven_first k).1,(seven_first k).2,seven_cost k⟩

/-- The number of overlapping length-ten windows outside the cyclic language
of the standard highway, over the *entire infinite* colour sequence. -/
def TotalDefects (s : State) (a : Nat) : Prop :=
  ∃ threshold, ∀ n, threshold ≤ n → (badStarts s n).length = a

theorem total_of_cost (s : State) (a b : Nat) (h : s.head.hist = 1)
    (bound : ∀ t, cost illegal (b+t) s = a) : TotalDefects s a := by
  refine ⟨b, ?_⟩
  intro n hn
  rw [← cost_eq_windows s n h, show n+9 = b+(n+9-b) by omega, bound]

theorem seven_total (k : Nat) : TotalDefects (family k) (10308 + 47*k) :=
  total_of_cost _ _ _ rfl (seven_cost k)

theorem unbounded_connected (bound : Nat) :
    ∃ s : State, s.head = origin ∧ SevenBlack s ∧ FourConnected s ∧ Box3x4 s ∧
      ∃ E N, StandardFrom s E ∧ (∀ j, StandardFrom s j → E ≤ j) ∧
        TotalDefects s N ∧ bound < N := by
  obtain ⟨a,b,c,d,e,_⟩ := seven bound
  exact ⟨family bound,rfl,a,b,c,onset bound,10308+47*bound,d,e,
    seven_total bound,by omega⟩

end Langton

