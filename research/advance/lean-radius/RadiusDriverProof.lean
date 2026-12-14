import RadiusSensor

/-! A successful replay gives exact totals for every fee on the
    register and every number of copies. The deterministic observer
    never changes the physical motion. -/

namespace Langton.Exclusion.Radius.Driver

theorem total_cons (f : Nat → Nat) (u : Nat) (xs : List Nat) :
    total f (u::xs) = total f xs + f u := by
  have aux (ys : List Nat) (a b : Nat) :
      ys.foldl (fun a u => a+f u) (a+b) = ys.foldl (fun a u => a+f u) a + b := by
    induction ys generalizing a with
    | nil => rfl
    | cons v ys ih =>
      rw [List.foldl_cons,List.foldl_cons,show a+b+f v=a+f v+b by omega,ih]
  exact aux xs 0 (f u)

variable [Codec]

structure Checked (d : Nat) (c : Int) (s : State) (n : Nat) (w : Walk) : Prop where
  sheet : Sheet d c s n [] w.job
  steps : Sensor.wideSteps d c n s = w.copied.length
  charges : ∀ f, Sensor.cost f n s = total f w.full
  copied : ∀ f, Sensor.wideCost f d c n s = total f w.copied

theorem first {s : Shape} (ok : fits s) (d : Nat) (c : Int) :
    Checked d c (seed s) 0 ⟨lay s start,[],[]⟩ :=
  ⟨(sheet_zero d c s).laid ok,rfl,fun _ => rfl,fun _ => rfl⟩

theorem Checked.next {d c s n w} (book : Checked d c s n w)
    (ok : valid w.job.a w.job.x w.job.y) :
    Checked d c s (n+1) ⟨move Codec.update d c w.job,raw w.job::w.full,
      if inBand d c w.job then raw w.job::w.copied else w.copied⟩ := by
  refine ⟨book.sheet.next ok rfl,?_,?_,?_⟩
  · rw [Sensor.wideSteps,last_weight,book.sheet.run]
    change Sensor.wideSteps d c n s + (if inBand d c w.job then 1 else 0) =
      (if inBand d c w.job then raw w.job::w.copied else w.copied).length
    rw [book.steps]
    split <;> rfl
  · intro f
    rw [last_fee,book.sheet.run,book.charges]
    exact (total_cons f _ _).symm
  · intro f
    rw [Sensor.wideCost,last_weight,book.sheet.run]
    change Sensor.wideCost f d c n s + (if inBand d c w.job then f (raw w.job) else 0) =
      total f (if inBand d c w.job then raw w.job::w.copied else w.copied)
    rw [book.copied]
    split
    · exact (total_cons f _ _).symm
    · rfl

theorem scan_sound {d c s n k w z} (book : Checked d c s n w)
    (done : scan Codec.update d c k w.full w.copied w.job = some z) :
    Checked d c s (n+k) z := by
  induction k generalizing n w with
  | zero =>
    rw [scan,Option.some.injEq] at done
    subst z
    exact book
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i ok
      rw [show n+k.succ=n+1+k by omega]
      exact ih (book.next ok) done
    · contradiction

theorem execute_sound {d c s n z}
    (done : execute Codec.update d c n s = some z) :
    Checked d c (seed s) n z := by
  rw [execute] at done
  split at done
  · rename_i fit
    simpa only [Nat.zero_add] using scan_sound (k:=n) (first fit d c) done
  · contradiction

theorem Checked.right {d c s n w} (book : Checked d c (seed s) n w)
    (hd : 0 < d) (hc : 0 < c) (empty : deep (c+4*d) s)
    (join : joined w) (last : high d c w) (f : Nat → Nat) (k : Nat) :
    Sensor.cost f (n+k*w.copied.length) (Sensor.shiftSeed (k*d) (seed s)) =
      total f w.full + k*total f w.copied := by
  have initial : low c (seed s).head = true := decide_eq_true hc
  have finish : low (c+4*d) (Sensor.run n (seed s)).head = false := by
    rw [book.sheet.run]
    exact decide_eq_false (Int.not_lt_of_ge (of_decide_eq_true last))
  have sync := crossed (book.sheet.left.symm.trans ((beq_iff_eq.mp join).trans book.sheet.right))
  have eq := (Sensor.pumpRight f d c n (seed s) hd initial finish
    (deep_white empty (Int.le_refl _)) sync k).2
  rwa [book.steps,book.charges,book.copied] at eq

theorem Checked.left {c s n w} (book : Checked 1 c (seed s) n w)
    (hc : 0 < c) (empty : deep (c+4) s) (join : joined w) (last : lowEnd c w)
    (f : Nat → Nat) (k : Nat) :
    Sensor.cost f (n+k*w.copied.length) (Sensor.shiftSeed k (seed s)) =
      total f w.full + k*total f w.copied := by
  have initial : low c (seed s).head = true := decide_eq_true hc
  have finish : low c (Sensor.run n (seed s)).head = true := by
    rw [book.sheet.run]; exact last
  have sync := crossed (book.sheet.left.symm.trans ((beq_iff_eq.mp join).trans book.sheet.right))
  have eq := (Sensor.pump f c n (seed s) initial finish
    (deep_white empty (Int.le_refl _)) sync k).2
  have steps : Sensor.stripSteps c n (seed s) = w.copied.length := book.steps
  have totalEq : Sensor.stripCost f c n (seed s) = total f w.copied := book.copied f
  rwa [steps,book.charges,totalEq] at eq

end Langton.Exclusion.Radius.Driver
