import RadiusSensor

/-! The synchronized labels of the first campaign. Each cycle counted
    by a label consists of consecutive legal length-21 words, ending
    just before a possible jump. -/

namespace Langton.Exclusion.Radius

abbrev ordinary : Codec := ⟨Radius.remember⟩
attribute [local instance] ordinary

def suffix (s : State) (n : Nat) : Nat := (Sensor.run n s).head.hist
def label (s : State) (n : Nat) : Nat := suffix s n / 1048576
def seen (s : State) (n : Nat) : Nat := 2*suffix s n + bit (run n s)

theorem fee_seen (f : Nat → Nat) (s : State) (n : Nat) :
    Sensor.fee f (Sensor.run n s) = f (seen s n) := by
  rw [Sensor.fee,equal_reads]
  rfl

theorem suffix_step (s : State) (n : Nat) :
    suffix s (n+1) = remember (suffix s n) (bit (run n s)) := by
  rw [suffix,last_run,←equal_reads]
  rfl

theorem suffix_mark (s : State) (n : Nat) (start : s.head.hist < 1048576) :
    suffix s n % 1048576 = Cost.hist s n := by
  induction n with
  | zero => exact Nat.mod_eq_of_lt start
  | succ n ih =>
    rw [suffix_step,Cost.hist_step,←ih,remember]
    omega

theorem label_step (s : State) (n : Nat) :
    label s (n+1) = label s n + pay21 (seen s n % 2097152) := by
  rw [label,label,suffix_step,remember,seen]
  omega

theorem label_mono (s : State) {i j : Nat} (h : i ≤ j) :
    label s i ≤ label s j := by
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le h
  clear h
  induction d with
  | zero => exact Nat.le_refl _
  | succ d ih => rw [←Nat.add_assoc,label_step]; omega

theorem seen_label (s : State) (n : Nat) : seen s n / 2097152 = label s n := by
  have := Windows.bit_bound (run n s)
  rw [seen,label]
  omega

theorem seen_word (s : State) (i : Nat) (start : s.head.hist < 1048576) :
    seen s (i+20) % 2097152 = Motif.block s 21 i := by
  have := Windows.bit_bound (run (i+20) s)
  rw [seen,← twentyone,←suffix_mark _ _ start]
  omega

theorem label_raise (s : State) (i : Nat) (start : s.head.hist < 1048576)
    (bad : Motif.missing s 21 i) :
    label s (i+20) < label s (i+20+1) := by
  have val := charged s i
  rw [Mark.fee,mark_read,show 2*(Mark.run (i+20) s).head.hist + bit (run (i+20) s)
    = Motif.block s 21 i from twentyone s i,bad,if_pos rfl] at val
  rw [label_step s (i+20),seen_word s i start,val]
  omega

def gratis (tags : List Nat) (f : Nat → Nat) : Prop :=
  ∀ u, u % 2097152 ∈ legal21 → u / 2097152 ∈ tags → f u = 0

structure Tagged (c : Int) (s : State) (n : Nat) (u : Shape) (j : Job)
    (a : Nat) (tags : List Nat) : Prop where
  sheet : Sheet 1 c s n u j
  steps : Sensor.stripSteps c n s = a
  free : ∀ f, gratis tags f → Sensor.stripCost f c n s = 0

theorem begin_tagged (c : Int) (u : Shape) : Tagged c (seed u) 0 u start 0 [] :=
  ⟨sheet_zero ..,rfl,fun _ _ => rfl⟩

theorem Tagged.laid {c s n u j a tags} (t : Tagged c s n u j a tags)
    (fit : fits u) : Tagged c s n [] (lay u j) a tags :=
  ⟨t.sheet.laid fit,t.steps,t.free⟩

theorem Tagged.next {c s n u j a tags} (t : Tagged c s n u j a tags)
    (h : permitted c j) (clear : u.contains (pos j) = false) :
    Tagged c s (n+1) u (tick c j) (a+count c j) (record c j tags) := by
  obtain ⟨valid,allowed⟩ := Bool.and_eq_true _ _ |>.mp h
  refine ⟨t.sheet.next valid clear,?_,?_⟩
  · rw [Sensor.stripSteps,last_weight,t.sheet.run]
    change Sensor.stripSteps c n s + count c j = _
    rw [t.steps]
  · intro f bill
    have old : gratis tags f := by
      intro x ok mem
      apply bill x ok
      unfold record
      split
      · exact List.mem_insert_of_mem mem
      · exact mem
    rw [Sensor.stripCost,last_weight,t.sheet.run]
    change Sensor.stripCost f c n s + (if band c j then Sensor.fee f (state u j) else 0) = 0
    rw [t.free _ old,Nat.zero_add]
    split
    · rename_i inside
      simp only [inside,Bool.not_true,Bool.false_or] at allowed
      rw [Sensor.fee,bit,state_read clear]
      apply bill
      · rw [← List.contains_iff_mem,← Std.HashSet.contains_ofList]
        exact allowed
      · rw [record,if_pos inside]
        change (2*j.hist + (if lookup j.a j.x j.y then 1 else 0))/2097152 ∈ _
        rw [show (2*j.hist + (if lookup j.a j.x j.y then 1 else 0))/2097152 =
            j.hist/1048576 by split <;> omega]
        exact List.mem_insert_self ..
    · rfl

theorem prepared {u : Shape} (deepEnough : deep 256 u) {s t : Job} {n k a b : Nat}
    {tags more : List Nat} (progress : Tagged 22 (seed u) n u s a tags)
    (result : pre k a tags s = some (t,b,more)) :
    Tagged 22 (seed u) (n+k) u t b more := by
  induction k generalizing s n a tags with
  | zero =>
    simp only [pre,Option.some.injEq,Prod.mk.injEq] at result
    obtain ⟨rfl,rfl,rfl⟩ := result
    exact progress
  | succ k ih =>
    rw [pre] at result
    split at result
    · rename_i h
      obtain ⟨low,ok⟩ := Bool.and_eq_true _ _ |>.mp h
      have clear : u.contains (pos s) = false := by
        apply Bool.eq_false_iff.mpr
        intro used
        have h₁ := of_decide_eq_true low
        have h₂ := of_decide_eq_true
          (List.all_eq_true.mp deepEnough _ (List.contains_iff_mem.mp used))
        exact Int.not_le_of_gt h₁ h₂
      rw [show n+k.succ = n+1+k by omega]
      exact ih (progress.next ok clear) result
    · contradiction

end Langton.Exclusion.Radius
