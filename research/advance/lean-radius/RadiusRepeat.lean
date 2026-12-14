import RadiusTags

/-! A valid labeled trace transports every price function vanishing
    on the recorded labels and legal words. In both terminal half-planes
    the repeated trace has a certified standard tail. -/

namespace Langton.Exclusion.Radius
attribute [local instance] ordinary

theorem stop_of_ready {s : State} {n : Nat} (start : s.head.hist < 1048576)
    (ready : Ready (Sensor.run n s)) (seen : suffix s n % 1048576 = 199862) :
    Cost.Stop s n := by
  refine ⟨fixed_of_ready ?_,(suffix_mark s n start).symm.trans seen⟩
  have eq := alike s n
  unfold Ready at *
  rw [eq.1,eq.2.1,eq.2.2] at ready
  exact ready

theorem first_steps (s : Shape) (i : Nat) :
    height (Sensor.run i (seed s)).head.pos ≤ (i:Int) := by
  induction i with
  | zero => exact Int.le_refl 0
  | succ i ih =>
    rw [last_run]
    change height (advance (Sensor.run i (seed s)).head.pos _) ≤ _
    generalize (turn _ _) = d
    match d with
    | 0 | 1 | 2 | _+3 => simp only [advance,height] at *; omega

theorem same_padding {s : Shape} {c : Int} (cp : 22 ≤ c) (init : deep (c+4) s)
    (k : Nat) (f : Nat → Nat) :
    Sensor.cost f 20 (Sensor.shiftSeed k (seed s)) = Sensor.cost f 20 (seed s) := by
  have white := deep_white init (Int.le_refl _)
  have same : Sensor.LeftAgree c (Sensor.shiftSeed k (seed s)) (seed s) := by
    refine ⟨rfl,?_⟩
    intro p hp
    change (seed s).tape (p.1 + 2*(k:Int),p.2 + 2*(k:Int)) = (seed s).tape p
    rw [white _ (by unfold height at *; dsimp; omega),white _ (by omega)]
  apply same.cost_of_low
  intro i hi
  have := first_steps s i
  exact decide_eq_true (by omega)

structure Repeat (s t : State) (n m : Nat) (tags : List Nat) : Prop where
  stop : Cost.Stop t m
  free : ∀ f, gratis tags f → Sensor.cost f m t = Sensor.cost f n s
  early : ∀ f, Sensor.cost f 20 t = Sensor.cost f 20 s

theorem repeated {c : Int} {n a : Nat} {tags : List Nat} {s : Shape} {j : Job}
    (cp : 22 ≤ c) (init : deep (c+4) s) (t : Tagged c (seed s) n [] j a tags)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (k : Nat) :
    Repeat (seed s) (Sensor.shiftSeed k (seed s)) n (n+k*a) tags := by
  have path := t.sheet
  have sync : Sensor.crossings (c+4) n (seed s) =
      (Sensor.crossings c n (seed s)).map pushHead :=
    crossed (d:=1) (path.left.symm.trans (agree.trans path.right))
  have initial : low c (seed s).head = true := decide_eq_true (show (0:Int) < c by omega)
  have white := deep_white init (Int.le_refl _)
  simp only [terminal,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq] at done
  have r : Ready (state [] j) := by rw [state_nil]; exact ready_sound done.2 _
  rw [← t.steps]
  rcases done.1.2 with left | right
  · have ending : low c (Sensor.run n (seed s)).head = true := by
      rw [path.run]
      exact decide_eq_true ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp left).1).1)
    have lift (f : Nat → Nat) := Sensor.pump f c n (seed s) initial ending white sync k
    have fin := (lift id).1
    rw [path.run] at fin
    refine ⟨stop_of_ready (show 1 < 1048576 by decide) (transfer_left left fin r) ?_,?_,same_padding cp init k⟩
    · rw [suffix,fin.1]; exact done.1.1
    · intro f ok
      rw [(lift f).2,t.free f ok,Nat.mul_zero,Nat.add_zero]
  · have ending : low (c+4) (Sensor.run n (seed s)).head = false := by
      rw [path.run]
      exact decide_eq_false (Int.not_lt_of_ge
        ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp right).1).1))
    have lift (f : Nat → Nat) :=
      Sensor.pumpRight f 1 c n (seed s) (by decide) initial ending white sync k
    simp only [Nat.mul_one] at lift
    have fin := (lift id).1
    rw [path.run] at fin
    refine ⟨stop_of_ready (show 1 < 1048576 by decide) (drop_pull (transfer_right right fin r)) ?_,
      ?_,same_padding cp init k⟩
    · exact (congrArg (fun h : Head => h.hist % 1048576) fin.1).trans done.1.1
    · intro f ok
      have zero : Sensor.wideCost f 1 c n (seed s) = 0 := t.free f ok
      change Sensor.cost f (n+k*Sensor.wideSteps 1 c n (seed s)) _ = _
      rw [(lift f).2,zero,Nat.mul_zero,Nat.add_zero]

end Langton.Exclusion.Radius
