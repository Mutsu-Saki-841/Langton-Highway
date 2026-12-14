import RadiusRepeat
import RadiusCounts

/-! Terminal copies have the same costs up through length 21. For
    larger windows only a bounded number of labels can contribute
    additional defects, at most r-20 for each label. -/

namespace Langton.Exclusion.Radius
attribute [local instance] ordinary
open Motif

def shortBill (r u : Nat) := charge r (u%2097152)

theorem small_price (s : State) (start : s.head.hist < 1048576)
    {r : Nat} (hr : r ≤ 21) (n : Nat) :
    Sensor.cost (shortBill r) (n+20) s =
      Sensor.cost (shortBill r) 20 s + defects s r n := by
  induction n with
  | zero => simp [Motif.defects]
  | succ n ih =>
    rw [Nat.succ_add,last_fee _ _ (n+20),ih,fee_seen,shortBill,
      seen_word s _ start,charge_formula hr,Cost.defects_add,Nat.add_assoc]

theorem price_at_stop {s : State} {e r : Nat} (start : s.head.hist < 1048576)
    (stop : Cost.Stop s e) (late : 20 ≤ e) (hr : r ≤ 21) :
    Sensor.cost (shortBill r) e s = Sensor.cost (shortBill r) 20 s + defects s r e := by
  have eq := small_price s start hr (e-20)
  rw [Nat.sub_add_cancel late] at eq
  rw [defects_stable _ r (e-20) e (rewind stop late) (by omega)]
  exact eq

theorem Repeat.short {s t : State} {n m : Nat} {tags : List Nat}
    (h : Repeat s t n m tags) (original : Cost.Stop s n)
    (first : s.head.hist < 1048576) (next : t.head.hist < 1048576)
    (nLate : 20 ≤ n) (mLate : 20 ≤ m) {r : Nat} (hr : r ≤ 21) :
    defects t r m = defects s r n := by
  have paid := h.free (shortBill r) (fun _ ok _ => charge_zero ok)
  rw [price_at_stop next h.stop mLate hr,price_at_stop first original nLate hr,h.early] at paid
  exact Nat.add_left_cancel paid

def outside (tags : List Nat) (u : Nat) := if u / 2097152 ∈ tags then 0 else 1

theorem no_extra (tags : List Nat) : gratis tags (outside tags) := by
  intro u _ mem
  exact if_pos mem

theorem at_most (s : State) (n : Nat) (tags : List Nat) :
    Sensor.cost (outside tags) n s ≤ n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [last_fee,fee_seen,outside]
    split <;> omega

def external (s : State) (tags : List Nat) (i : Nat) : Bool :=
  decide (label s (i+20) ∉ tags)

def marked (s : State) (tags : List Nat) (r i : Nat) : Bool :=
  decide (label s (i+20) ∈ tags) && missing s r i

theorem external_paid (s : State) (tags : List Nat) (n : Nat) :
    amount (external s tags) n ≤ Sensor.cost (outside tags) (n+20) s := by
  induction n with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    rw [amount_next,Nat.succ_add,last_fee _ _ (n+20),fee_seen,outside,seen_label,external]
    by_cases mem : label s (n+20) ∈ tags <;> simp [mem,ih]

theorem warning (s : State) {i r : Nat} (bad : missing s r i) :
    ∃ j, j ≤ r-21 ∧ missing s 21 (i+j) := by
  apply Classical.byContradiction
  intro h
  have reads : ∀ j, j ≤ r-21 → missing s 21 (i+j) = false :=
    fun j hj => Bool.eq_false_iff.mpr (fun ok => h ⟨j,hj,ok⟩)
  obtain ⟨p,hp,g⟩ := recover _ reads
  exact (missing_iff _ _ _).mp bad ⟨p,hp,fun t ht => g t (by omega)⟩

theorem one_label (s : State) (start : s.head.hist < 1048576) (a n r : Nat)
    (hr : 21 ≤ r) : amount (marked s [a] r) n ≤ r-20 := by
  apply amount_span
  intro i j first last
  simp only [marked,Bool.and_eq_true,decide_eq_true_eq,List.mem_singleton] at first last
  obtain ⟨z,hz,pay⟩ := warning s first.2
  apply Nat.lt_of_not_ge
  intro late
  have lower := label_mono s (show i+20 ≤ i+z+20 by omega)
  have jump := label_raise s (i+z) start pay
  have upper := label_mono s (show i+z+20+1 ≤ j+20 by omega)
  omega

theorem marked_le (s : State) (start : s.head.hist < 1048576)
    (tags : List Nat) (n r : Nat) (hr : 21 ≤ r) :
    amount (marked s tags r) n ≤ tags.length * (r-20) := by
  induction tags with
  | nil => simp [amount,marked]
  | cons a tags ih =>
    rw [List.length_cons,Nat.succ_mul]
    refine Nat.le_trans (amount_cover ?_ _) (Nat.add_le_add ih (one_label s start a n r hr))
    intro i ok
    simp only [marked,Bool.and_eq_true,decide_eq_true_eq,List.mem_cons,
      List.not_mem_nil,or_false] at ok ⊢
    rcases ok.1 with h|h
    · exact Or.inr ⟨h,ok.2⟩
    · exact Or.inl ⟨h,ok.2⟩

theorem Repeat.long {s t : State} {n m : Nat} {tags : List Nat}
    (h : Repeat s t n m tags) (start : t.head.hist < 1048576) (late : 20 ≤ m)
    {r : Nat} (hr : 21 ≤ r) :
    defects t r m ≤ n + tags.length * (r-20) := by
  have charged := external_paid t tags (m-20)
  rw [Nat.sub_add_cancel late,h.free _ (no_extra tags)] at charged
  rw [defects_stable _ r (m-20) m (rewind h.stop late) (by omega)]
  change amount (missing t r) (m-20) ≤ _
  refine Nat.le_trans (amount_cover ?_ _) (Nat.add_le_add (Nat.le_trans charged (at_most ..))
    (marked_le t start tags _ _ hr))
  intro i bad
  by_cases mem : label t (i+20) ∈ tags <;> simp [external,marked,mem,bad]

end Langton.Exclusion.Radius
