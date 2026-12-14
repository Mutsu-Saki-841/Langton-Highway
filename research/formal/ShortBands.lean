import ShortVisits

/-!
At translation n, the n+1 consecutive strips from height 22 up to
height 26+4n carry one and the same marked event list, up to translation.
In particular each contributes 220 steps and 47 illegal length-ten reads.
-/
namespace Langton.Short
open Seam

/-- A strip includes its lower boundary and excludes its upper one. -/
def stripEvents (c : Int) (m : Nat) (s : State) : List Event :=
  (visits (c+4) true m s).filter (fun e => !(low c e.1))

def level (i : Nat) : Int := 22 + 4*(i:Int)
def move (i : Nat) (e : Event) : Event := (jumpHead i e.1,e.2)

private def inside (c : Int) (e : Event) := low (c+4) e.1 && !(low c e.1)

private theorem strip_cons (c : Int) (m : Nat) (s : State) :
    stripEvents c (m+1) s =
      if inside c (event s) then event s :: stripEvents c m (step s)
      else stripEvents c m (step s) := by
  unfold stripEvents
  rw [visits]
  cases a : low (c+4) s.head <;> cases b : low c s.head <;>
    simp [inside,event,a,b]

private theorem strip_outer {c b : Int} (le : b ≤ c) (m : Nat) (s : State) :
    stripEvents c m s = (visits b false m s).filter (inside c) := by
  induction m generalizing s with
  | zero => rfl
  | succ m ih =>
    rw [strip_cons,visits,ih]
    cases h : low b s.head with
    | true =>
      have h' : low c s.head = true :=
        decide_eq_true (Int.lt_of_lt_of_le (of_decide_eq_true h) le)
      simp [inside,event,h']
    | false => simp [List.filter_cons]

private theorem shift_strip (j : Fin 17) (n i : Nat) :
    stripEvents (level (i+1)) (E j (n+1) - 1) (seed j (n+1)) =
      (stripEvents (level i) (E j n - 1) (seed j n)).map pushEvent := by
  have h : 22 ≤ level i := by unfold level; omega
  have h' : 26 ≤ level i + 4 := by omega
  rw [show level (i+1) = level i + 4 by unfold level; omega,
    strip_outer h',strip_outer h,outer,List.filter_map]
  have eq : inside (level i+4) ∘ pushEvent = inside (level i) := by
    funext e
    simp only [inside,Function.comp_apply,pushEvent,low_push]
  rw [eq]

private theorem move_zero : move 0 = id := by
  funext e
  simp [move,jumpHead,jumpPoint]

private theorem move_succ (i : Nat) : pushEvent ∘ move i = move (i+1) := by
  funext e
  simp only [Function.comp_apply,pushEvent,move,pushHead,pushPoint,jumpHead,jumpPoint]
  congr 3 <;> omega

/-- Agreement of complete logs, including the heading, the history register
and the current read. Individual events need not be consecutive in time. -/
theorem band (j : Fin 17) (n i : Nat) (hi : i ≤ n) :
    stripEvents (level i) (E j n - 1) (seed j n) =
      (stripEvents 22 22874 seed1176).map (move i) := by
  induction i generalizing n with
  | zero =>
    rw [move_zero,List.map_id]
    change stripEvents 22 _ _ = _
    unfold stripEvents
    rw [show (22:Int)+4 = 26 by decide, visits26]
  | succ i ih =>
    cases n with
    | zero => omega
    | succ n =>
      rw [shift_strip,ih n (by omega),List.map_map,move_succ]

private theorem strip_spec (c : Int) (m : Nat) (s : State) :
    (stripEvents c m s).length = stripSteps c m s ∧
    tally (charge illegal) (stripEvents c m s) = stripCost illegal c m s := by
  induction m generalizing s with
  | zero => exact ⟨rfl,rfl⟩
  | succ m ih =>
    have h := ih (step s)
    simp only [stripSteps,stripCost,tally] at h ⊢
    rw [strip_cons,weight,weight]
    have h' : inside c (event s) = (low (c+4) s.head && !(low c s.head)) := rfl
    have he : charge illegal (event s) = fee illegal s := rfl
    cases h₀ : inside c (event s) <;>
      simp [← h',h₀,h.1,h.2,he,Nat.add_comm]

private theorem moved_score (i : Nat) (xs : List Event) :
    tally (charge illegal) (xs.map (move i)) = tally (charge illegal) xs := by
  simp only [tally,List.map_map]
  rfl

theorem band_counts (j : Fin 17) (n i : Nat) (hi : i ≤ n) :
    stripSteps (level i) (E j n - 1) (seed j n) = 220 ∧
    stripCost illegal (level i) (E j n - 1) (seed j n) = 47 := by
  rw [← (strip_spec _ _ _).1, ← (strip_spec _ _ _).2,band j n i hi,
    List.length_map,moved_score,(strip_spec _ _ _).1,(strip_spec _ _ _).2]
  exact ⟨replay1176_steps,replay1176_bad⟩

/-- From the common terminal phase on, no site at height 22 or higher
is ever revisited. Its colour at the last mismatch is permanent. -/
theorem frozen (j : Fin 17) (n t : Nat) (p : Point) (hp : 22 ≤ height p) :
    (run (E j n - 1 + t) (seed j n)).tape p =
    (run (E j n - 1) (seed j n)).tape p := by
  induction t with
  | zero => rfl
  | succ t ih =>
    have ne : p ≠ (run (E j n - 1 + t) (seed j n)).head.pos := by
      rw [(common_future j n t).1]
      intro h
      rw [h] at hp
      exact Int.not_lt.mpr hp (of_decide_eq_true (reference_stays t))
    rw [← Nat.add_assoc,Tail.run_add _ 1]
    simp only [run,step,flip,if_neg ne,ih]

/-- The stationary motif of one strip. -/
def ink := sharedInk26.filter (fun p => decide (22 ≤ height p))

private theorem partition (xs : List Point) :
    (xs.filter (fun p => decide (height p < 22))).length +
      (xs.filter (fun p => decide (22 ≤ height p))).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons p xs ih =>
    by_cases h : height p < 22
    · simp [h, Int.not_le.mpr h]
      omega
    · simp [h, Int.not_lt.mp h]
      omega

theorem ink_size : ink.length = 24 := by
  have less : sharedInk26.filter (fun p => decide (height p < 22)) = sharedInk := by
    rw [sharedInk26,sharedInk,List.filter_filter]
    apply List.filter_congr
    intro p _
    rw [Bool.eq_iff_iff,Bool.and_eq_true]
    simp only [decide_eq_true_eq]
    omega
  have total := partition sharedInk26
  rw [less,sharedInk_size,sharedInk26_size] at total
  unfold ink
  omega

def bandInk (i : Nat) := ink.map (jumpPoint i)

theorem bandInk_size (i : Nat) : (bandInk i).length = 24 := by
  rw [bandInk,List.length_map,ink_size]

theorem bandInk_nodup (i : Nat) : (bandInk i).Nodup := by
  have h : ink.Nodup := List.Pairwise.filter _ sharedInk26_nodup
  apply List.pairwise_map.mpr
  apply h.imp
  intro p q ne he
  apply ne
  simp only [jumpPoint,Prod.mk.injEq] at he
  apply Prod.ext <;> omega

private theorem terminal_shift (j : Fin 17) (n i : Nat) (hi : i ≤ n)
    (p : Point) (hp : 22 ≤ height p) :
    (run (E j n - 1) (seed j n)).tape (jumpPoint i p) =
    (run (E j (n-i) - 1) (seed j (n-i))).tape p := by
  induction i generalizing n with
  | zero => simp [jumpPoint]
  | succ i ih =>
    cases n with
    | zero => omega
    | succ n =>
      have high : ¬ height (jumpPoint (i+1) p) < 26 := by
        simp only [height,jumpPoint] at hp ⊢
        omega
      have pull : pullPoint (jumpPoint (i+1) p) = jumpPoint i p := by
        apply Prod.ext <;> simp only [pullPoint,jumpPoint] <;> omega
      rw [terminal_step]
      simp only [glue,decide_eq_true_eq,if_neg high,shift,pull,Nat.succ_sub_succ]
      exact ih n (by omega)

private theorem mem_ink (j : Fin 17) (n : Nat) (p : Point) :
    p ∈ ink ↔ 22 ≤ height p ∧ height p < 26 ∧ (run (E j n - 1) (seed j n)).tape p = true := by
  rw [ink,List.mem_filter,sharedInk26_spec j n,decide_eq_true_eq,and_comm]

/-- Exactly the same 24 black sites, translated by i(-2,-2), persist
in every one of the n+1 strips for the entire subsequent walk. -/
theorem bandInk_spec (j : Fin 17) (n i t : Nat) (hi : i ≤ n) (p : Point) :
    p ∈ bandInk i ↔ level i ≤ height p ∧ height p < level (i+1) ∧
      (run (E j n - 1 + t) (seed j n)).tape p = true := by
  rw [bandInk,List.mem_map]
  constructor
  · rintro ⟨q,hq,rfl⟩
    obtain ⟨a,b,c⟩ := (mem_ink j (n-i) q).mp hq
    have h : height (jumpPoint i q) = height q + 4*(i:Int) := by
      simp only [height,jumpPoint]
      omega
    rw [frozen j n t _ (by omega),terminal_shift j n i hi q a]
    exact ⟨by unfold level; omega,by unfold level; omega,c⟩
  · rintro ⟨a,b,c⟩
    let q : Point := (p.1 + 2*(i:Int),p.2 + 2*(i:Int))
    have eq : jumpPoint i q = p := by simp [jumpPoint,q]
    have h : height q + 4*(i:Int) = height p := by
      simp only [q,height]
      omega
    unfold level at a b
    have hq : 22 ≤ height q := by omega
    refine ⟨q,(mem_ink j (n-i) q).mpr ⟨hq,by omega,?_⟩,eq⟩
    rw [← terminal_shift j n i hi q hq,eq,← frozen j n t p (by omega)]
    exact c

end Langton.Short
