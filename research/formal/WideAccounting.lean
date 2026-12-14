import WideTransfer
import Accounting

namespace Langton.Seam

theorem jump_width (c : Int) (d : Nat) :
    c + 4 * ((d+1 : Nat) : Int) = c + 4 * (d : Int) + 4 := by omega

theorem jump_crossings (d : Nat) (c : Int) (n : Nat) (s : State) :
    crossings (c+4*(d:Int)) n (jumpState d s) =
      (crossings c n s).map (jumpHead d) := by
  induction d with
  | zero =>
    have h : jumpHead 0 = id := by funext a; simp [jumpHead, jumpPoint]
    simp [jumpState_zero, h]
  | succ d ih =>
    have next : jumpHead (d+1) = pushHead ∘ jumpHead d :=
      funext (jumpHead_succ d)
    rw [jump_width, jumpState_succ, cross_shift, ih, List.map_map, next]

private theorem jump_tally (d : Nat) (c : Int) (f : Event → Nat)
    (inv : ∀ e, f (pushEvent e) = f e) (n : Nat) (s : State) :
    tally f (visits (c+4*(d:Int)) false n (jumpState d s)) =
      tally f (visits c false n s) := by
  induction d with
  | zero => simp [jumpState_zero]
  | succ d ih =>
    rw [jump_width, jumpState_succ, invariant_tally _ f inv, ih]

private theorem lower_record {c : Int} {m n : Nat} {t s : State}
    (d : Nat)
    (h : visits (c+4*(d:Int)) true m t = visits (c+4*(d:Int)) true n s) :
    visits c true m t = visits c true n s := by
  induction d with
  | zero => simpa using h
  | succ d ih =>
    apply ih
    rw [jump_width] at h
    rw [inner_visits _ m t, inner_visits _ n s, h]

theorem lower_word {c : Int} {m n : Nat} {t s : State}
    (d : Nat) (hd : 0 < d)
    (h : visits (c+4*(d:Int)) true m t = visits (c+4*(d:Int)) true n s) :
    crossings c m t = crossings c n s := by
  obtain ⟨d, rfl⟩ := Nat.exists_eq_succ_of_ne_zero (Nat.ne_of_gt hd)
  have sh : c + 4 * ((d+1 : Nat) : Int) = (c+4)+4*(d:Int) := by omega
  rw [sh] at h
  rw [inner_crossings c m t, inner_crossings c n s, lower_record d h]

def band (c u : Int) (f : Event → Nat) (n : Nat) (s : State) : Nat :=
  weight (fun t => if low u t.head && !(low c t.head) then f (event t) else 0) n s

private theorem split_band {c u : Int} (hcu : c ≤ u) (f : Event → Nat)
    (n : Nat) (s : State) :
    tally f (visits u true n s) = tally f (visits c true n s) + band c u f n s := by
  unfold band tally
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [weight]
    have recEq := ih (step s)
    simp at recEq
    by_cases h : low c s.head = true
    · have h' : low u s.head = true := by
        simp [low] at h ⊢
        omega
      simp [visits,h,h']
      omega
    · cases h' : low u s.head <;> simp [visits,h,h'] <;> omega

theorem wide_insert {c : Int} {n m k : Nat} {s t u : State}
    (d : Nat) (f : Event → Nat) (inv : ∀ e, f (pushEvent e) = f e)
    (prior : visits (c+4*(d:Int)) true m t = visits (c+4*(d:Int)) true n s)
    (lhs : visits (c+4*(d:Int)) true k u = visits (c+4*(d:Int)) true n s)
    (rhs : visits (c+4*(d:Int)) false k u =
      visits (c+4*(d:Int)) false m (jumpState d t)) :
    total f k u = total f m t + band c (c+4*(d:Int)) f n s := by
  have hcu : c ≤ c+4*(d:Int) := by omega
  rw [split_total (c+4*(d:Int)) f k u, lhs, rhs, jump_tally d c f inv,
      split_band hcu, split_total c f m t, lower_record d prior]
  omega

theorem wide_increments {c : Int} {n m k : Nat} {s t u : State}
    (d : Nat) (illegal : Nat → Nat)
    (prior : visits (c+4*(d:Int)) true m t = visits (c+4*(d:Int)) true n s)
    (lhs : visits (c+4*(d:Int)) true k u = visits (c+4*(d:Int)) true n s)
    (rhs : visits (c+4*(d:Int)) false k u =
      visits (c+4*(d:Int)) false m (jumpState d t)) :
    k = m + wideSteps d c n s ∧
    cost illegal k u = cost illegal m t + wideCost illegal d c n s := by
  have a := wide_insert d (fun _ => 1) (fun _ => rfl) prior lhs rhs
  have b := wide_insert d (charge illegal) (fun _ => rfl) prior lhs rhs
  rw [total_one, total_one] at a
  rw [total_fee, total_fee] at b
  exact ⟨a,b⟩

end Langton.Seam
