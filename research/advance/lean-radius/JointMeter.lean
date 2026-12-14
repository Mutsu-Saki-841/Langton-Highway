import JointTape

/-! The final label can be removed from both affine bounds. A
    defective r-window contains a defective 21-window in the forward
    test, so its departure label must strictly precede the last. -/

namespace Langton.Exclusion.Radius.Joint
attribute [local instance] ordinary
open Motif

theorem Trace.meter {c : Int} {n a : Nat} {tags events : List Nat} {s : Shape} {j : Job}
    (t : Trace c (seed s) n [] j a tags events)
    (cp : 22 ≤ c) (init : deep (c+4) s)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (k : Nat) :
    label (Sensor.shiftSeed k (seed s)) (n+k*a) = j.hist/1048576 ∧
    ∀ m, Sensor.cost (levy m) (n+k*a) (Sensor.shiftSeed k (seed s)) =
      Sensor.cost (levy m) n (seed s) + k*(active events m).length := by
  have path := t.marked.sheet
  have sync : Sensor.crossings (c+4) n (seed s) =
      (Sensor.crossings c n (seed s)).map pushHead :=
    crossed (d:=1) (path.left.symm.trans (agree.trans path.right))
  have initial : low c (seed s).head = true := decide_eq_true (show (0:Int) < c by omega)
  have white := deep_white init (Int.le_refl _)
  simp only [terminal,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq] at done
  rw [← t.marked.steps]
  rcases done.1.2 with left | right
  · have ending : low c (Sensor.run n (seed s)).head = true := by
      rw [path.run]
      exact decide_eq_true ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp left).1).1)
    have lift (f : Nat → Nat) := Sensor.pump f c n (seed s) initial ending white sync k
    constructor
    · have fin := (lift id).1
      rw [path.run] at fin
      rw [label,suffix,fin.1]
      rfl
    · intro m
      rw [(lift (levy m)).2,t.sold]
  · have ending : low (c+4) (Sensor.run n (seed s)).head = false := by
      rw [path.run]
      exact decide_eq_false (Int.not_lt_of_ge
        ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp right).1).1))
    have lift (f : Nat → Nat) :=
      Sensor.pumpRight f 1 c n (seed s) (by decide) initial ending white sync k
    simp only [Nat.mul_one] at lift
    constructor
    · have fin := (lift id).1
      rw [path.run] at fin
      exact congrArg (fun h : Head => h.hist / 1048576) fin.1
    · intro m
      have cost : Sensor.wideCost (levy m) 1 c n (seed s) = (active events m).length := t.sold m
      change Sensor.cost (levy m) (n+k*Sensor.wideSteps 1 c n (seed s)) _ = _
      rw [(lift (levy m)).2,cost]

theorem before {s : State} {n : Nat} (start : s.head.hist < 1048576)
    (stop : Cost.Stop s n) (late : 20 ≤ n) {i r : Nat} (bad : missing s r i) :
    label s (i+20) ≠ label s n := by
  obtain ⟨d,_,pay⟩ := warning s bad
  have early : i+d < n-20 := by
    apply Nat.lt_of_not_ge
    intro h
    rw [clean _ _ (rewind stop late) _ _ h] at pay
    contradiction
  have a := label_mono s (show i+20 ≤ i+d+20 by omega)
  have b := label_raise s _ start pay
  have c := label_mono s (show i+d+20+1 ≤ n by omega)
  omega

theorem accounted {s : State} {r m : Nat} (before : ∀ i, missing s r i → label s (i+20) ≠ m)
    (n : Nat) : defects s r n ≤ Sensor.cost (levy m) (n+20) s := by
  induction n with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    rw [Cost.defects_add,Nat.succ_add,last_fee _ _ (n+20),fee_seen,levy,seen_label]
    by_cases bad : missing s r n
    · rw [if_pos bad,if_pos (bne_iff_ne.mpr (before n bad))]
      omega
    · rw [if_neg bad]
      omega

theorem no_double (s : State) (n m : Nat) : Sensor.cost (levy m) n s ≤ n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [last_fee,fee_seen,levy]
    split <;> omega

theorem refined {s t : State} {n e m : Nat} {tags : List Nat}
    (h : Repeat s t n e tags) (last : label t e = m) (start : t.head.hist < 1048576)
    (late : 20 ≤ e) {r : Nat} (hr : 21 ≤ r) :
    defects t r e ≤ n + (active tags m).length * (r-20) ∧
    defects t r e ≤ Sensor.cost (levy m) e t := by
  have early (i : Nat) (bad : missing t r i) : label t (i+20) ≠ m :=
    last ▸ before start h.stop late bad
  have charged := external_paid t tags (e-20)
  rw [Nat.sub_add_cancel late,h.free _ (no_extra tags)] at charged
  have all := accounted early (e-20)
  rw [Nat.sub_add_cancel late] at all
  rw [defects_stable _ r (e-20) e (rewind h.stop late) (by omega)]
  refine ⟨?_,all⟩
  change amount (missing t r) (e-20) ≤ _
  refine Nat.le_trans (amount_cover ?_ _) (Nat.add_le_add (Nat.le_trans charged (at_most ..))
    (marked_le t start (active tags m) _ _ hr))
  intro i bad
  by_cases mem : label t (i+20) ∈ tags
  · exact Or.inr ((Bool.and_eq_true _ _).mpr ⟨decide_eq_true (List.mem_filter.mpr
      ⟨mem,bne_iff_ne.mpr (early _ bad)⟩),bad⟩)
  · exact Or.inl (decide_eq_true mem)

end Langton.Exclusion.Radius.Joint
