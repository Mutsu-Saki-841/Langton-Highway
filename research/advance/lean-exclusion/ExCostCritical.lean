import ExCostShape

/-! The ordinary family at exact cost 8011. Its onset escapes to
    infinity because the first 4k+9 reads still agree with blank, whereas
    the final five-window count is much larger than on blank. -/

namespace Langton.Exclusion.Cost

def anchor (k : Nat) : Site := later (-143,-120) k
def critical (k : Nat) : State := seed (translates (decoded 0x8FB5) (anchor k))

theorem critical_geometry (k : Nat) :
    InRectangle (critical k) (anchor k) 4 4 ∧
    TightCorner (critical k) (anchor k) ∧ (critical k).tape (anchor k) = true ∧
    radius (anchor k) = 143+2*k ∧ distance (anchor k) = 263+4*k := by
  have corner : (critical k).tape (anchor k) = true := by
    exact List.contains_iff_mem.mpr (List.mem_map.mpr
      ⟨(0,0),by decide,by simp [plus]⟩)
  have box : InRectangle (critical k) (anchor k) 4 4 := by
    intro q hq
    obtain ⟨u,hu,rfl⟩ := List.mem_map.mp (seed_support hq)
    have lo := (grid_iff 4 4 u).mp (List.mem_filter.mp hu).1
    simp only [plus]; omega
  refine ⟨box,⟨fun p hp => ⟨(box p hp).1,(box p hp).2.2.1⟩,⟨_,corner,rfl⟩,
      ⟨_,corner,rfl⟩⟩,corner,?_,?_⟩ <;> simp only [radius,distance,anchor,later] <;> omega

theorem height_step (s : State) :
    height (Mark.step s).head.pos ≤ height s.head.pos + 1 := by
  change height (advance s.head.pos (turn s.head.dir (black s))) ≤ height s.head.pos + 1
  unfold advance height
  split <;> omega

theorem height_max (n : Nat) : height (Mark.run n allWhite).head.pos ≤ (n:Int) := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [mark_run_last]
    have := height_step (Mark.run n allWhite)
    omega

theorem untouched (k : Nat) :
    Mark.LeftAgree (256+4*(k:Int)) (critical k) allWhite := by
  have high : deep 256 lastOrdinary := by decide +kernel
  rw [critical,anchor,shift_seed]
  refine ⟨rfl,?_⟩
  intro p hp
  apply deep_white high (Int.le_refl _)
  unfold height at *
  omega

theorem same_prefix (k : Nat) (w : Nat → Nat) (n : Nat) (early : n ≤ 4*k+9) :
    Mark.cost w n (critical k) = Mark.cost w n allWhite := by
  apply (untouched k).cost_of_low
  intro i hi
  have bound := height_max i
  exact decide_eq_true (by omega)

theorem empty_start : Mark.cost f5 9 allWhite = 0 ∧ Mark.cost f10 9 allWhite = 6 := by
  decide +kernel

theorem empty_counts (ok : single [] = some (199,4542)) (n : Nat) :
    Mark.cost f5 n allWhite ≤ 208 := by
  obtain ⟨e,_,endAt⟩ := (single_sound ok).endAt
  have final : Motif.defects allWhite 5 (n+e) = 199 := (endAt.late (n+e) (by omega)).1
  have low : score allWhite 5 n ≤ 199 :=
    Nat.le_trans (prefix_mono allWhite 5 (n-9) (n+e) (by omega)) (Nat.le_of_eq final)
  have := (raw allWhite n).1
  have := (padding allWhite (min n 9)).1
  omega

theorem critical_costs (run : primary lastOrdinary = some (8011,157973)) (k : Nat) :
    ∃ e, End (critical k) e 8011 157967 := by
  have paid : Paid (critical k) 8011 157973 := by
    rw [critical,anchor,shift_seed]
    exact primary_sound run k
  obtain ⟨e,endAt,f,g⟩ := paid
  have earliest : 9 ≤ e := by
    have := (padding (critical k) e).1
    omega
  have eq := raw (critical k) e
  rw [Nat.min_eq_right earliest,same_prefix k f5 9 (by omega),same_prefix k f10 9 (by omega),
      empty_start.1,empty_start.2] at eq
  refine ⟨e,?_⟩
  have a := endAt.result
  rw [show score (critical k) 5 e = 8011 by omega,
    show score (critical k) 10 e = 157967 by omega] at a
  exact a

theorem critical_values (blank : single [] = some (199,4542))
    (run : primary lastOrdinary = some (8011,157973)) (k : Nat) :
    ∃ e, 4*k < e ∧ Values (critical k) e 8011 157967 := by
  obtain ⟨_,ending⟩ := critical_costs run k
  obtain ⟨e,_,val⟩ := ending.earliest
  refine ⟨e,?_,val⟩
  apply Nat.lt_of_not_ge
  intro short
  have scoreAt : score (critical k) 5 (e+9) = 8011 := by
    rw [score,Nat.add_sub_cancel]
    exact (to_end val).five
  have rawAt := (raw (critical k) (e+9)).1
  rw [same_prefix k f5 _ (by omega)] at rawAt
  have := empty_counts blank (e+9)
  omega

theorem unbounded_8011 (blank : single [] = some (199,4542))
    (run : primary lastOrdinary = some (8011,157973)) (B : Nat) :
    ∃ s : State, ∃ b : Site, s.head = origin ∧ InRectangle s b 4 4 ∧
      TightCorner s b ∧ s.tape b = true ∧ B < radius b ∧ B < distance b ∧
      ∃ e, B < e ∧ Values s e 8011 157967 := by
  obtain ⟨box,corner,ink,rad,dist⟩ := critical_geometry (B+1)
  obtain ⟨e,larger,val⟩ := critical_values blank run (B+1)
  exact ⟨critical (B+1),anchor (B+1),rfl,box,corner,ink,by omega,by omega,e,by omega,val⟩

end Langton.Exclusion.Cost
