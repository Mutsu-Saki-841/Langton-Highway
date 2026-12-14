import Transfer
import Replay

/-!
An infinite certificate for the post-pump history of the seven-cell example.
The proof does not infer permanence from any finite number of repetitions.
Only one short block and the ink on a forward-invariant region are needed.
-/
namespace Langton.Tail

theorem run_add (i j : Nat) (s : State) : run (i+j) s = run j (run i s) := by
  induction i generalizing s with
  | zero => simp [run]
  | succ i ih => rw [Nat.succ_add, run, run, ih]

theorem cost_add (i j : Nat) (s : State) :
    cost illegal (i+j) s = cost illegal i s + cost illegal j (run i s) := by
  induction i generalizing s with
  | zero => simp [run, cost]
  | succ i ih => rw [Nat.succ_add, cost, cost, run, ih, Nat.add_assoc]

def slide (k : Nat) (p : Point) : Point :=
  (p.1 - 2*(k : Int), p.2 + 2*(k : Int))

def undo (p : Point) : Point := (p.1 + 2, p.2 - 2)

def slideHead (k : Nat) (a : Head) : Head := {a with pos := slide k a.pos}

def cone (p : Point) : Prop := p.2 ≥ 24 ∧ height p < 22
instance (p : Point) : Decidable (cone p) := by unfold cone; infer_instance

theorem cone_slide (p : Point) (hp : cone p) : cone (slide 1 p) := by
  simp only [cone, height, slide] at *
  omega

theorem slide_add (k : Nat) (p : Point) : slide (k+1) p = slide k (slide 1 p) := by
  apply Prod.ext <;> simp [slide] <;> omega

theorem slide_inj {k : Nat} {p q : Point} : slide k p = slide k q ↔ p = q := by
  cases p; cases q; simp [slide]

theorem advance_slide (k : Nat) (p : Point) (d : Nat) :
    advance (slide k p) d = slide k (advance p d) := by
  unfold advance
  split <;> apply Prod.ext <;> simp [slide] <;> omega

def Match (k : Nat) (a b : State) : Prop :=
  a.head = slideHead k b.head ∧ ∀ p, cone p → a.tape (slide k p) = b.tape p

namespace Match
variable {k : Nat} {a b : State}

theorem read (h : Match k a b) (hb : cone b.head.pos) : black a = black b := by
  unfold black
  rw [h.1]
  exact h.2 _ hb

theorem pay (h : Match k a b) (hb : cone b.head.pos) : fee illegal a = fee illegal b := by
  simp only [fee, bit, h.1, h.read hb, slideHead]

theorem next (h : Match k a b) (hb : cone b.head.pos) : Match k (step a) (step b) := by
  constructor
  · simp only [step, h.1, h.read hb, nextHead, slideHead, advance_slide]
  · intro p hp
    simp only [step, flip, h.1, slideHead, slide_inj, h.2 p hp, h.2 _ hb]

theorem follow (h : Match k a b) (n : Nat)
    (stay : ∀ i, i < n → cone (run i b).head.pos) :
    Match k (run n a) (run n b) ∧ cost illegal n a = cost illegal n b := by
  induction n generalizing a b with
  | zero => exact ⟨h, rfl⟩
  | succ n ih =>
    have c : cone b.head.pos := stay 0 (Nat.zero_lt_succ n)
    have r := ih (h.next c) (fun i h' => stay (i+1) (Nat.succ_lt_succ h'))
    exact ⟨r.1, by rw [cost, cost, h.pay c, r.2]⟩

theorem compose (h : Match k a b) {s : State} (t : Match 1 b s) : Match (k+1) a s := by
  constructor
  · rw [h.1, t.1]
    unfold slideHead
    rw [slide_add k]
  · intro p hp
    rw [slide_add, h.2 _ (cone_slide p hp), t.2 p hp]
end Match

/- Finite support lets us check equality on an infinite half-strip. -/
def touched : Nat → State → List Point
  | 0, _ => []
  | n+1, a => a.head.pos :: touched n (step a)

theorem support (n : Nat) (s : State) (p : Point) (h : (run n s).tape p = true) :
    s.tape p = true ∨ p ∈ touched n s := by
  induction n generalizing s with
  | zero => exact Or.inl h
  | succ n ih =>
    simp only [touched, List.mem_cons]
    rcases ih (step s) h with hh | hh
    · by_cases he : p = s.head.pos
      · exact Or.inr (Or.inl he)
      · exact Or.inl (by simpa [step, flip, he] using hh)
    · exact Or.inr (Or.inr hh)

def anchor : State := run 105 end1176
def nextAnchor : State := run 104 anchor
def seeds : List Point := end1176Cells ++ touched 105 end1176
def points : List Point := seeds ++ (seeds ++ touched 104 anchor).map undo

theorem seeds_cover (p : Point) (hp : anchor.tape p = true) : p ∈ seeds := by
  rw [seeds, List.mem_append]
  rcases support 105 end1176 p hp with hh | hh
  · left
    simp only [end1176, List.contains_iff_mem] at hh
    exact hh
  · exact Or.inr hh

theorem points_cover (p : Point) (hp : nextAnchor.tape (slide 1 p) = true) : p ∈ points := by
  rw [points, List.mem_append, List.mem_map]
  right
  refine ⟨slide 1 p, ?_, ?_⟩
  · rw [List.mem_append]
    exact (support 104 anchor (slide 1 p) hp).imp_left (seeds_cover _)
  · apply Prod.ext <;> simp [undo, slide]

theorem one_tile : Match 1 nextAnchor anchor := by
  have seen : points.all (fun p => decide (cone p →
      nextAnchor.tape (slide 1 p) = anchor.tape p)) = true := by native_decide
  constructor
  · change nextAnchor.head = slideHead 1 anchor.head
    native_decide
  · intro p hp
    by_cases h : p ∈ points
    · exact (of_decide_eq_true ((List.all_eq_true.mp seen) p h)) hp
    · have hn : nextAnchor.tape (slide 1 p) ≠ true := fun t => h (points_cover p t)
      have hs : anchor.tape p ≠ true := fun t => h (List.mem_append_left _ (seeds_cover p t))
      simp [Bool.eq_false_iff.mpr hn, Bool.eq_false_iff.mpr hs]

theorem stays (i : Nat) (hi : i < 104) : cone (run i anchor).head.pos := by
  have f : ∀ j : Fin 104, cone (run j.val anchor).head.pos := by native_decide
  exact f ⟨i, hi⟩

theorem tile_reads (i : Nat) (hi : i < 104) :
    bit (run i anchor) = letter (99+i) := by
  have f : ∀ j : Fin 104, bit (run j.val anchor) = letter (99+j.val) := by native_decide
  exact f ⟨i, hi⟩

theorem tile_cost (i : Nat) (hi : i ≤ 104) : cost illegal i anchor = 0 := by
  have f : ∀ j : Fin 105, cost illegal j.val anchor = 0 := by native_decide
  exact f ⟨i, by omega⟩

theorem intro_stays (i : Nat) (hi : i < 105) :
    low 22 (run i end1176).head = true := by
  have h : ∀ j : Fin 105, low 22 (run j.val end1176).head = true := by native_decide
  exact h ⟨i, hi⟩

theorem intro_bits (i : Nat) (hi : i < 104) :
    bit (run (1+i) end1176) = letter (99+i) := by
  have f : ∀ j : Fin 104, bit (run (1+j.val) end1176) = letter (99+j.val) := by native_decide
  exact f ⟨i, hi⟩

theorem intro_bad : bit end1176 ≠ bit (run 104 end1176) := by native_decide

theorem intro_fee : cost illegal 105 end1176 = 7 := by native_decide

theorem begin_tail {a : State} (h : LeftAgree 22 a end1176) :
    Match 0 (run 105 a) anchor ∧ cost illegal 105 a = 7 := by
  have r := h.run_of_low 105 intro_stays
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · rw [r.1]
    simp [anchor, slideHead, slide]
  · intro p hp
    have hz : slide 0 p = p := by simp [slide]
    rw [hz]
    exact r.2 p hp.2
  · rw [h.cost_of_low illegal 105 intro_stays, intro_fee]

theorem intro_same {a : State} (h : LeftAgree 22 a end1176) (i : Nat) (hi : i < 105) :
    bit (run i a) = bit (run i end1176) :=
  (h.run_of_low i (fun j hj => intro_stays j (by omega))).bit_eq (intro_stays i hi)

theorem forever {a : State} (h : Match 0 a anchor) (k : Nat) :
    Match k (run (104*k) a) anchor ∧ cost illegal (104*k) a = 0 := by
  induction k with
  | zero => exact ⟨h, rfl⟩
  | succ k ih =>
    rw [Nat.mul_succ, run_add, cost_add]
    have tile := ih.1.follow 104 stays
    refine ⟨tile.1.compose one_tile, ?_⟩
    rw [ih.2, tile.2, tile_cost 104 (by decide)]

theorem after {a : State} (h : Match 0 a anchor) (t : Nat) :
    bit (run t a) = letter (99+t) ∧ cost illegal t a = 0 := by
  let k := t / 104
  let i := t % 104
  have e : t = 104*k + i := (Nat.div_add_mod t 104).symm
  have hi : i < 104 := Nat.mod_lt _ (by decide)
  have hk := forever h k
  have r := hk.1.follow i (fun j hj => stays j (by omega))
  have same : bit (run i (run (104*k) a)) = bit (run i anchor) := by
    simp only [bit, r.1.read (stays i hi)]
  have ph : letter (99 + t) = letter (99 + i) := by
    unfold letter
    have eq : (99+t)%104 = (99+i)%104 := by omega
    rw [eq]
  rw [ph, e, run_add, cost_add, same, hk.2, r.2, tile_cost i (by omega)]
  exact ⟨tile_reads i hi, rfl⟩

theorem infinite {a : State} (h : LeftAgree 22 a end1176) (t : Nat) :
    bit (run (1+t) a) = letter (99+t) := by
  by_cases ht : t < 104
  · rw [intro_same h (1+t) (by omega)]
    exact intro_bits t ht
  · have e : 1+t = 105+(t-104) := by omega
    rw [e, run_add, (after (begin_tail h).1 (t-104)).1]
    have h' : 99+t = (99+(t-104))+104 := by omega
    exact (letter_period (99+(t-104))).symm.trans (congrArg letter h'.symm)

theorem zero_more {a : State} (h : LeftAgree 22 a end1176) (t : Nat) :
    cost illegal (105+t) a = 7 := by
  rw [cost_add, (begin_tail h).2, (after (begin_tail h).1 t).2]

theorem mismatch {a : State} (h : LeftAgree 22 a end1176) :
    bit a ≠ bit (run 104 a) := by
  rw [h.bit_eq (intro_stays 0 (by decide)), intro_same h 104 (by decide)]
  exact intro_bad

end Langton.Tail

