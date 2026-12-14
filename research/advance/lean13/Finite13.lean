import Conflict13

/-!
A forced axial repetition would require a fresh black cell beyond every
finite bound.  Only finiteness at the beginning is required.
-/
namespace Langton.Thirteen
open Windows Guard
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

/-- Black sites of the complete tape can be covered by a finite list. -/
def FiniteInk (s : State) : Prop :=
  ∃ cells : List Point, ∀ z, s.tape z = true → z ∈ cells

theorem finiteStep {s : State} (hs : FiniteInk s) : FiniteInk (step s) := by
  obtain ⟨cells,cover⟩ := hs
  refine ⟨s.head.pos :: cells,?_⟩
  intro z hz
  by_cases eq : z = s.head.pos
  · exact List.mem_cons.mpr (.inl eq)
  · exact List.mem_cons.mpr (.inr (cover _ (by simpa [step,flip,eq] using hz)))

theorem finiteRun {s : State} (hs : FiniteInk s) (n : Nat) : FiniteInk (run n s) := by
  induction n with
  | zero => exact hs
  | succ n ih => rw [run_last]; exact finiteStep ih

/-- Component along the displacement of the forced block. -/
def along (d : Nat) (z : Point) : Int :=
  if d = 0 then z.1 else if d = 1 then -z.2 else if d = 2 then -z.1 else z.2

theorem alongAdd (d : Nat) (p q : Point) : along d (add p q) = along d p + along d q := by
  by_cases d0 : d = 0
  · simp [along,add,d0]
  by_cases d1 : d = 1
  · simp [along,add,d1]; omega
  by_cases d2 : d = 2
  · simp [along,add,d2]; omega
  simp [along,add,d0,d1,d2]

theorem boundList (cells : List Point) (d : Nat) (o : Point) :
    ∃ n : Nat, ∀ q ∈ cells, along d q ≤ along d o + (n:Int) := by
  induction cells with
  | nil => exact ⟨0,by simp⟩
  | cons a rest ih =>
    obtain ⟨m,hm⟩ := ih
    refine ⟨m + (along d a - along d o).toNat,?_⟩
    intro z hz
    rcases List.mem_cons.mp hz with eq|tail
    · subst z; omega
    · have := hm z tail; omega

def Clear (s : State) (n : Nat) : Prop :=
  ∀ q, along (s.head.dir%4) s.head.pos + (n:Int) < along (s.head.dir%4) q → s.tape q = false

theorem finiteClear {s : State} (hs : FiniteInk s) : ∃ n, Clear s n := by
  obtain ⟨cells,cover⟩ := hs
  obtain ⟨n,ub⟩ := boundList cells (s.head.dir%4) s.head.pos
  refine ⟨n,?_⟩
  intro z hz
  apply Bool.eq_false_iff.mpr
  intro black
  have := ub z (cover _ black)
  omega

theorem untouchedBefore (s : State) (q : Point) (n : Nat)
    (no : ∀ i, i < n → q ≠ (run i s).head.pos) :
    (run n s).tape q = s.tape q := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [run_last]
    simp only [step,flip,if_neg (no n (by omega)),ih (fun i hi => no i (by omega))]

theorem geometry : ∀ d : Fin 4,
    (walk push d 28).2 = d ∧ along d (walk push d 28).1 = 4 ∧
    along d (walk push d 11).1 = 2 ∧
    (∀ i : Fin 11, along d (walk push d i).1 ≤ 1) ∧
    (∀ i : Fin 28, along d (walk push d i).1 ≤ 4) := by decide

theorem projected (s : State) (word : ∀ i, i < 28 → reads s i = push i)
    (i : Nat) (hi : i ≤ 28) :
    along (s.head.dir%4) (run i s).head.pos =
    along (s.head.dir%4) s.head.pos + along (s.head.dir%4) (walk push (s.head.dir%4) i).1 := by
  rw [(pathAt s push i (fun j hj => word j (by omega))).1,alongAdd]

theorem freshRead (s : State) (i : Nat) (clear : Clear s 0)
    (jump : along (s.head.dir%4) (run i s).head.pos = along (s.head.dir%4) s.head.pos + 2)
    (prior : ∀ j, j < i → along (s.head.dir%4) (run j s).head.pos ≤
      along (s.head.dir%4) s.head.pos + 1) :
    reads s i = 0 := by
  have white := clear (run i s).head.pos (by omega)
  have no : ∀ j, j < i → (run i s).head.pos ≠ (run j s).head.pos := by
    intro j hj eq
    rw [eq] at jump
    have := prior j hj
    omega
  rw [reads,bit,black,untouchedBefore s _ i no,white]
  rfl

theorem shiftClear (s : State) (n k : Nat) (clear : Clear s (n+1))
    (heading : (run k s).head.dir % 4 = s.head.dir%4)
    (jump : along (s.head.dir%4) (run k s).head.pos = along (s.head.dir%4) s.head.pos + 4)
    (inside : ∀ i, i < k → along (s.head.dir%4) (run i s).head.pos ≤
      along (s.head.dir%4) s.head.pos + 4) : Clear (run k s) n := by
  intro q h
  rw [heading,jump] at h
  have no : ∀ i, i < k → q ≠ (run i s).head.pos := by
    intro i hi eq
    have := inside i hi
    rw [eq] at h
    omega
  rw [untouchedBefore s _ _ no]
  exact clear q (by omega)

theorem blockNeedsBlack (s : State) (word : ∀ i, i < 28 → reads s i = push i)
    (clear : Clear s 0) : False := by
  obtain ⟨_,_,high,early,_⟩ := geometry ⟨s.head.dir%4,by omega⟩
  have zero : reads s 11 = 0 := by
    apply freshRead s 11 clear
    · exact (projected s word 11 (by decide)).trans
        (congrArg (fun z => along (s.head.dir%4) s.head.pos + z) high)
    · intro j hj
      rw [projected s word j (by omega)]
      exact Int.add_le_add_left (early ⟨j,hj⟩) _
  have one := (word 11 (by decide)).trans (show push 11 = 1 by decide)
  exact Nat.zero_ne_one (zero.symm.trans one)

theorem blockReduces {s : State} (word : ∀ i, i < 28 → reads s i = push i)
    (n : Nat) (clear : Clear s (n+1)) : Clear (run 28 s) n := by
  obtain ⟨dir,high,_,_,inside⟩ := geometry ⟨s.head.dir%4,by omega⟩
  apply shiftClear s n 28 clear ((pathAt s push 28 word).2.trans dir)
  · exact (projected s word 28 (by decide)).trans
      (congrArg (fun z => along (s.head.dir%4) s.head.pos + z) high)
  · intro i hi
    rw [projected s word i (by omega)]
    exact Int.add_le_add_left (inside ⟨i,hi⟩) _

theorem noRightBounded (n : Nat) (s : State) (h : Good s)
    (clear : Clear s n) : pack (reads s) 14 ≠ 14871 := by
  induction n generalizing s with
  | zero =>
    intro right
    exact blockNeedsBlack s (forced h right).1 clear
  | succ n ih =>
    intro right
    obtain ⟨word,next⟩ := forced h right
    exact ih _ (h.later 28) (blockReduces word n clear) next

theorem firstFourteen (s : State) (hs : FiniteInk s) (h : Good s) :
    atStart s 14 := by
  obtain ⟨n,clear⟩ := finiteClear hs
  rcases classify h with ok|left|right
  · exact ok
  · exact False.elim (noLeft h left)
  · exact False.elim (noRightBounded n s h clear right)

theorem finiteThirteen (s : State) (hs : FiniteInk s)
    (h : ∀ i, atStart (run i s) 13) :
    ∃ p, p < 104 ∧ ∀ t, reads s t = letter (p+t) := by
  apply fromHere
  intro i
  exact firstFourteen _ (finiteRun hs i) (Good.later h i)

#print axioms finiteThirteen
end Langton.Thirteen
