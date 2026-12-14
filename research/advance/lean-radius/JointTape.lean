import JointRayKernel
import RadiusOrdinary

/-! In addition to the set of labels we keep a list with multiplicity,
    one entry for each departure from the band. Its final label may
    cross the band again after the true onset. -/

namespace Langton.Exclusion.Radius.Joint
attribute [local instance] ordinary

def levy (m u : Nat) : Nat := if u/2097152 != m then 1 else 0

theorem levy_read (m : Nat) (s : State) : Sensor.fee (levy m) s =
    if s.head.hist/1048576 != m then 1 else 0 := by
  have := Windows.bit_bound s
  rw [Sensor.fee,levy,show (2*s.head.hist + bit s)/2097152 = s.head.hist/1048576 by omega]

structure Trace (c : Int) (s : State) (n : Nat) (u : Shape) (j : Job)
    (a : Nat) (tags events : List Nat) : Prop where
  marked : Tagged c s n u j a tags
  sold : ∀ m, Sensor.stripCost (levy m) c n s = (active events m).length

theorem initial (c : Int) (u : Shape) : Trace c (seed u) 0 u start 0 [] [] :=
  ⟨begin_tagged ..,fun _ => rfl⟩

theorem Trace.laid {c s n u j a tags events} (t : Trace c s n u j a tags events)
    (fit : fits u) : Trace c s n [] (lay u j) a tags events :=
  ⟨t.marked.laid fit,t.sold⟩

theorem Trace.next {c s n u j a tags events} (t : Trace c s n u j a tags events)
    (h : permitted c j) (clear : u.contains (pos j) = false) :
    Trace c s (n+1) u (tick c j) (a+count c j) (record c j tags) (note c j events) := by
  refine ⟨t.marked.next h clear,?_⟩
  intro m
  rw [Sensor.stripCost,last_weight,t.marked.sheet.run]
  change Sensor.stripCost (levy m) c n s +
    (if band c j then Sensor.fee (levy m) (state u j) else 0) = _
  rw [t.sold,levy_read]
  change (active events m).length +
    (if band c j then if j.hist/1048576 != m then 1 else 0 else 0) = _
  cases h : band c j <;> cases eq : (j.hist/1048576 != m) <;>
    simp only [active,note,h,eq,List.filter_cons,if_true,if_false,List.length_cons,
      Nat.add_zero,Bool.false_eq_true]

theorem warm {u : Shape} (deepEnough : deep 256 u) {s t : Job} {n k a b : Nat}
    {tags events more rest : List Nat} (progress : Trace 22 (seed u) n u s a tags events)
    (result : pre k a tags events s = some (t,b,more,rest)) :
    Trace 22 (seed u) (n+k) u t b more rest := by
  induction k generalizing s n a tags events with
  | zero =>
    simp only [pre,Option.some.injEq,Prod.mk.injEq] at result
    obtain ⟨rfl,rfl,rfl,rfl⟩ := result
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

end Langton.Exclusion.Radius.Joint
