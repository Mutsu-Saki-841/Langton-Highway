import ExWindows
import ExBoxes
import ExFastSound

/-! Translation-language statements and the three-way cover. This layer
    is independent of all precomputed positive ray examples. -/

namespace Langton.Exclusion

def sameSet (l r : Shape) : Bool := l.all r.contains && r.all l.contains

theorem sameSet_seed {l r : Shape} (h : sameSet l r) : seed l = seed r := by
  simp only [sameSet,Bool.and_eq_true,List.all_eq_true,List.contains_iff_mem] at h
  apply congrArg (State.mk origin)
  funext p
  rw [Bool.eq_iff_iff,List.contains_iff_mem,List.contains_iff_mem]
  exact ⟨h.1 p,h.2 p⟩

def stepCells (l : Shape) (n : Nat) := l.map (fun q => later q n)

theorem stepped_seed (l : Shape) (n : Nat) :
    seed (stepCells l n) = Mark.shiftSeed n (seed l) := by
  apply congrArg (State.mk origin)
  funext q
  rw [Bool.eq_iff_iff]
  simp only [seed,stepCells,List.contains_iff_mem,List.mem_map]
  constructor
  · rintro ⟨a,ha,rfl⟩
    simpa [later] using ha
  · intro h
    exact ⟨_,h,by simp [later]⟩

theorem later_seed {s l : Shape} {p : Site} {j : Nat}
    (h : sameSet (translates s p) (stepCells l j)) (k : Nat) :
    seed (translates s (later p k)) = Mark.shiftSeed (j+k) (seed l) := by
  rw [shift_seed,sameSet_seed h,stepped_seed]
  apply congrArg (State.mk origin)
  funext q
  change (seed l).tape (q.1+2*(k:Int)+2*(j:Int),q.2+2*(k:Int)+2*(j:Int)) =
    (seed l).tape (q.1+2*((j+k:Nat):Int),q.2+2*((j+k:Nat):Int))
  congr 1
  apply Prod.ext <;> simp <;> omega

theorem named_pair {s : Shape} (h : s ∈ named) : ∃ p, (s,p) ∈ special := by
  obtain ⟨⟨l,p⟩,hp,rfl⟩ := List.mem_map.mp h
  exact ⟨p,hp⟩

theorem pair_named {s : Shape} {p : Site} (h : (s,p) ∈ special) : s ∈ named :=
  List.mem_map.mpr ⟨_,h,rfl⟩

/-- An exhaustive covering. Membership in the three alternatives
    need not be exclusive. -/
theorem trichotomy {s : Shape} (h : classified s) (p : Site) :
    Certified (seed (translates s p)) ∨ p ∈ direct s ∨
      ∃ b, (s,b) ∈ special ∧ ∃ k, p = later b k := by
  obtain ⟨good,ok⟩ := Bool.and_eq_true _ _ |>.mp h
  rcases first_contact good p with covered | finite | ⟨b,hb,k,rfl⟩
  · exact Or.inl covered
  · exact Or.inr (Or.inl finite)
  have ch := List.all_eq_true.mp ok b hb
  rcases Bool.or_eq_true _ _ |>.mp ch with flagged | free
  · exact Or.inr (Or.inr ⟨b,List.contains_iff_mem.mp flagged,k,rfl⟩)
  · exact Or.inl (oneRay_sound free k)

def Unbounded (s : Shape) (r : Nat) : Prop :=
  ∀ B, ∃ p n, B < Motif.defects (seed (translates s p)) r n

theorem Unbounded.long {s : Shape} {r : Nat} (h : Unbounded s r) : 5 ≤ r := by
  apply Classical.byContradiction
  intro early
  obtain ⟨p,n,high⟩ := h 0
  rw [Motif.no_short_defects _ _ _ (by omega)] at high
  omega

theorem translate_same {s t : Shape} {p : Site} (eq : seed s = seed (translates t p))
    (a : Site) : seed (translates s a) = seed (translates t (plus a p)) := by
  have member (q : Site) : q ∈ s ↔ q ∈ translates t p := by
    rw [← List.contains_iff_mem,← List.contains_iff_mem]
    exact iff_of_eq (congrArg (fun u : State => u.tape q = true) eq)
  apply congrArg (State.mk origin)
  funext q
  rw [Bool.eq_iff_iff,List.contains_iff_mem,List.contains_iff_mem]
  simp only [translates,List.mem_map]
  constructor
  · rintro ⟨z,hz,rfl⟩
    obtain ⟨u,hu,rfl⟩ := List.mem_map.mp ((member _).mp hz)
    exact ⟨u,hu,by simp [plus,Int.add_assoc]⟩
  · rintro ⟨z,hz,rfl⟩
    exact ⟨plus p z,(member _).mpr (List.mem_map.mpr ⟨z,hz,rfl⟩),by simp [plus,Int.add_assoc]⟩

theorem Equivalent.transport {s t : Shape} (h : Equivalent s t) (r : Nat) :
    Unbounded s r ↔ Unbounded t r := by
  obtain ⟨p,eq⟩ := h
  constructor
  · intro large B
    obtain ⟨a,n,high⟩ := large B
    rw [translate_same eq] at high
    exact ⟨_,_,high⟩
  · intro large B
    obtain ⟨a,n,high⟩ := large B
    refine ⟨minus a p,n,?_⟩
    rw [translate_same eq,show plus (minus a p) p = a by simp [minus,plus]]
    exact high

theorem empty_bounded {s : Shape} (eq : seed s = seed []) (r : Nat) :
    ¬ Unbounded s r := by
  have h : Equivalent s [] := ⟨(0,0),eq⟩
  intro big
  obtain ⟨p,n,g⟩ := (h.transport _).mp big (bound r)
  have cert : Certified (seed (translates [] p)) := inactive (fun _ => rfl)
  exact Nat.not_lt_of_le (defects_le cert n r) g

end Langton.Exclusion
