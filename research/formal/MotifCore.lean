import Seven

/-!
The shortest missing factors of the standard word have length five.
We follow 01010 by taking the five most significant bits of the existing
ten-bit observer. A read at time i+9 pays for the occurrence starting at i.
This covers every starting index, including zero, without a boundary loss.
-/
namespace Langton.Motif
open Windows

/-- The numeral 10 in five bits, in chronological order. -/
def pattern (k : Nat) : Nat := if k = 1 ∨ k = 3 then 1 else 0

def block (s : State) (r i : Nat) :=
  pack (fun k => bit (run (i+k) s)) r

def cycle (r j : Nat) := pack (fun k => letter (j+k)) r

def hit (s : State) (i : Nat) : Bool := decide (block s 5 i = 10)

def missing (s : State) (r i : Nat) : Bool :=
  !((List.range 104).any (fun j => block s r i == cycle r j))

/-- Overlaps count separately. N is the number of candidate start indices. -/
def count (s : State) (N : Nat) :=
  ((List.range N).filter (hit s)).length

def defects (s : State) (r N : Nat) :=
  ((List.range N).filter (missing s r)).length

def Total (s : State) (z : Nat) : Prop :=
  ∃ E, ∀ N, E ≤ N → count s N = z

theorem hits_iff (s : State) (i : Nat) :
    hit s i = true ↔ ∀ k, k < 5 → bit (run (i+k) s) = pattern k := by
  rw [hit,decide_eq_true_eq,show 10 = pack pattern 5 by decide]
  exact pack_eq _ _ (fun _ => bit_bound _) (fun k => by unfold pattern; split <;> decide) 5

theorem hit_letters (s : State) (i : Nat) :
    hit s i = true ↔
    bit (run i s) = 0 ∧ bit (run (i+1) s) = 1 ∧ bit (run (i+2) s) = 0 ∧
    bit (run (i+3) s) = 1 ∧ bit (run (i+4) s) = 0 := by
  rw [hits_iff]
  constructor
  · intro h
    exact ⟨h 0 (by decide), h 1 (by decide), h 2 (by decide), h 3 (by decide), h 4 (by decide)⟩
  · rintro ⟨a,b,c,d,e⟩ k hk
    have : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 ∨ k = 4 := by omega
    rcases this with rfl | rfl | rfl | rfl | rfl
    · exact a
    · exact b
    · exact c
    · exact d
    · exact e

theorem missing_iff (s : State) (r i : Nat) :
    missing s r i = true ↔
    ¬ ∃ j, j < 104 ∧ ∀ k, k < r → bit (run (i+k) s) = letter (j+k) := by
  rw [missing,Bool.not_eq_true',← Bool.not_eq_true,List.any_eq_true]
  simp only [List.mem_range,beq_iff_eq]
  apply not_congr
  apply exists_congr
  intro j
  exact and_congr Iff.rfl (pack_eq _ _ (fun _ => bit_bound _) (fun _ => letter_bound _) r)

private def witness4 (x : Fin 16) : Nat :=
  [4,5,29,6,25,30,1,32,3,41,24,0,2,8,34,33][x.val]?.getD 0

theorem four_complete (x : Fin 16) : ∃ j, j < 104 ∧ cycle 4 j = x.val := by
  have h : ∀ y : Fin 16, witness4 y < 104 ∧ cycle 4 (witness4 y) = y.val := by decide
  exact ⟨_,h x⟩

/-- Every binary word of every length below five occurs in W. -/
theorem shorter (b : Nat → Nat) (hb : ∀ k, b k ≤ 1) (r : Nat) (hr : r < 5) :
    ∃ j, j < 104 ∧ ∀ k, k < r → b k = letter (j+k) := by
  obtain ⟨j,hj,h⟩ := four_complete ⟨pack b 4,pack_bound b hb 4⟩
  have eq := (pack_eq b (fun k => letter (j+k)) hb (fun _ => letter_bound _) 4).mp h.symm
  exact ⟨j,hj,fun k hk => eq k (by omega)⟩

set_option maxHeartbeats 1000000 in
theorem absent : ¬ ∃ j, j < 104 ∧ ∀ k, k < 5 → pattern k = letter (j+k) := by
  have finite : ∀ j : Fin 104, cycle 5 j.val ≠ 10 := by decide
  rintro ⟨j,hj,h⟩
  apply finite ⟨j,hj⟩
  rw [show 10 = pack pattern 5 by decide]
  exact (pack_eq _ _ (fun _ => letter_bound _) (fun k => by unfold pattern; split <;> decide) 5).mpr
    (fun k hk => (h k hk).symm)

theorem no_short_defects (s : State) (r N : Nat) (hr : r < 5) : defects s r N = 0 := by
  have h : missing s r = fun _ => false := by
    funext i
    apply Bool.eq_false_iff.mpr
    intro no
    exact (missing_iff _ _ _).mp no (shorter _ (fun _ => bit_bound _) _ hr)
  simp [defects,h]

theorem hit_missing (s : State) (r i : Nat) (hr : 5 ≤ r) (h : hit s i = true) :
    missing s r i = true := by
  apply (missing_iff s r i).mpr
  rintro ⟨j,hj,e⟩
  apply absent
  exact ⟨j,hj,fun k hk => ((hits_iff s i).mp h k hk).symm.trans (e k (by omega))⟩

theorem count_le (s : State) (r N : Nat) (hr : 5 ≤ r) : count s N ≤ defects s r N := by
  have h : (List.range N).filter (hit s) =
      ((List.range N).filter (missing s r)).filter (hit s) := by
    rw [List.filter_filter]
    apply List.filter_congr
    intro i _
    cases hx : hit s i with
    | false => rfl
    | true => simp [hit_missing s r i hr hx]
  unfold count defects
  rw [h]
  exact List.length_filter_le _ _

theorem clean (s : State) (E : Nat) (good : StandardFrom s E)
    (r i : Nat) (hi : E ≤ i) : missing s r i = false := by
  obtain ⟨phase,f⟩ := good
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le hi
  apply Bool.eq_false_iff.mpr
  intro h
  apply (missing_iff _ _ _).mp h
  refine ⟨(phase+d)%104,by omega,?_⟩
  intro k _
  rw [Nat.add_assoc,f,← Nat.add_assoc]
  simp only [letter,Nat.mod_add_mod]

private theorem stops (p : Nat → Bool) (E N : Nat) (h : E ≤ N)
    (b : ∀ i, E ≤ i → p i = false) :
    ((List.range N).filter p).length = ((List.range E).filter p).length := by
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
  induction d with
  | zero => rfl
  | succ d ih => simp [← Nat.add_assoc,List.range_succ,b (E+d) (by omega),ih]

theorem stable (s : State) (E N : Nat) (good : StandardFrom s E) (h : E ≤ N) :
    count s N = count s E := by
  apply stops _ _ _ h
  intro i hi
  apply Bool.eq_false_iff.mpr
  intro yes
  have := hit_missing s 5 i (by decide) yes
  rw [clean s E good 5 i hi] at this
  contradiction

theorem defects_stable (s : State) (r E N : Nat) (good : StandardFrom s E) (h : E ≤ N) :
    defects s r N = defects s r E :=
  stops _ _ _ h (clean s E good r)

/-- The classifier looks at the first five bits of a complete reading. -/
def pay (w : Nat) : Nat := if w / 32 = 10 then 1 else 0

private theorem top_five (b : Nat → Nat) (hb : ∀ k, b k ≤ 1) :
    pack b 10 / 32 = pack b 5 := by
  rw [pack_succ b 9,pack_succ b 8,pack_succ b 7,pack_succ b 6,pack_succ b 5]
  have := hb 9
  have := hb 8
  have := hb 7
  have := hb 6
  have := hb 5
  omega

theorem fee_at (s : State) (h : s.head.hist = 1) (i : Nat) :
    fee pay (run (i+9) s) = if hit s i then 1 else 0 := by
  have hi := late s h i
  rw [fee,if_neg (by omega),run_split,tenth,← read10_eq]
  have eq : read10 s i / 32 = block s 5 i :=
    top_five (fun k => bit (run (i+k) s)) (fun _ => bit_bound _)
  simp only [pay,eq,hit,decide_eq_true_eq]

theorem cost_add (m n : Nat) (s : State) :
    cost pay (m+n) s = cost pay m s + cost pay n (run m s) := by
  induction m generalizing s with
  | zero => simp [run,cost]
  | succ m ih => rw [Nat.succ_add,cost,cost,run,ih,Nat.add_assoc]

private theorem free (s : State) (h : s.head.hist = 1) (n : Nat) (hn : n ≤ 9) :
    cost pay n s = 0 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have lo := early s h n (by omega)
    have up := short_pow n hn
    rw [cost_add n 1,ih (by omega),cost,fee,if_pos (by omega)]
    rfl

theorem cost_count (s : State) (N : Nat) (h : s.head.hist = 1) :
    cost pay (N+9) s = count s N := by
  induction N with
  | zero => rw [free s h _ (by decide)]; rfl
  | succ n ih =>
    rw [Nat.succ_add,cost_add (n+9) 1,ih,cost,fee_at s h n]
    unfold count
    rw [List.range_succ,List.filter_append,List.length_append,List.filter_cons]
    cases hit s n <;> rfl

end Langton.Motif
