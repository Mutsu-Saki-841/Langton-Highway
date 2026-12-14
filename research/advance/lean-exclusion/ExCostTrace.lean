import ExCostFast

/-! Exact preservation of raw ten-bit charges under every repetition
    of an ordinary zero-cost strip, at either kind of terminal end. -/

namespace Langton.Exclusion.Cost

structure Ledger (c : Int) (base : State) (n : Nat) (u : Shape) (j : Job) (f g : Nat) : Prop where
  path : Trace c base n u j
  five : Mark.cost f5 n base = f
  ten : Mark.cost f10 n base = g

theorem Ledger.starting (c : Int) (u : Shape) : Ledger c (seed u) 0 u start 0 0 :=
  ⟨trace_zero ..,rfl,rfl⟩

theorem Ledger.laid {c base n u j f g} (a : Ledger c base n u j f g) (fit : fits u) :
    Ledger c base n [] (lay u j) f g := ⟨a.path.laid fit,a.five,a.ten⟩

theorem Ledger.next {c base n u j f g} (a : Ledger c base n u j f g)
    (ok : permitted c j) (empty : u.contains (pos j) = false) :
    let t := tick c j
    let z := (rate (t.hist%1024)).toNat
    Ledger c base (n+1) u t (f+z/2) (g+z%2) := by
  have step := a.path.next ok empty
  have eq : hist base (n+1) = (tick c j).hist := by rw [hist,step.run]; rfl
  dsimp only
  refine ⟨step,?_,?_⟩
  · rw [cost_last,(fee_pair base n).1,eq,a.five,(rates _).1]
  · rw [cost_last,(fee_pair base n).2,eq,a.ten,(rates _).2]

theorem prepared {s : Shape} (deepEnough : deep 256 s) {j f g n k out}
    (progress : Ledger 22 (seed s) n s j f g) (result : prepare k j f g = some out) :
    Ledger 22 (seed s) (n+k) s out.1 out.2.1 out.2.2 := by
  induction k generalizing j f g n with
  | zero => rw [prepare,Option.some.injEq] at result; subst out; exact progress
  | succ k ih =>
    rw [prepare] at result
    split at result
    · rename_i h
      obtain ⟨low,ok⟩ := Bool.and_eq_true _ _ |>.mp h
      have clear : s.contains (pos j) = false := by
        apply Bool.eq_false_iff.mpr
        intro used
        have h₁ := of_decide_eq_true low
        have h₂ := of_decide_eq_true
          (List.all_eq_true.mp deepEnough _ (List.contains_iff_mem.mp used))
        exact Int.not_le_of_gt h₁ h₂
      rw [show n+k.succ = n+1+k by omega]
      exact ih (progress.next ok clear) result
    · contradiction

private theorem weight_null {p q : State → Nat} (step : ∀ s, p s = 0 → q s = 0)
    {s : State} {n : Nat} (h : Mark.weight p n s = 0) : Mark.weight q n s = 0 := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [Mark.weight] at h ⊢
    obtain ⟨one,rest⟩ := Nat.add_eq_zero_iff.mp h
    rw [step _ one,ih rest]

theorem free_pair : ∀ u ∈ legal21, f5 u = 0 ∧ f10 u = 0 := by decide +kernel

theorem free_of_full {w : Nat → Nat} (ok : ∀ u ∈ legal21, w u = 0)
    {c : Int} {n : Nat} {s : State} (free : Mark.stripCost pay21 c n s = 0) :
    Mark.stripCost w c n s = 0 := by
  refine weight_null ?_ free
  intro a old
  dsimp only at old ⊢
  split
  · rename_i cond
    rw [if_pos cond,Mark.fee,pay21] at old
    split at old
    · rename_i present
      rw [table21,Std.HashSet.contains_ofList,List.contains_iff_mem] at present
      exact ok _ present
    · contradiction
  · rfl

def Paid (s : State) (f g : Nat) : Prop :=
  ∃ e, Stop s e ∧ Mark.cost f5 e s = f ∧ Mark.cost f10 e s = g

def Repeats (s : State) (f g : Nat) : Prop := ∀ k, Paid (Mark.shiftSeed k s) f g

theorem terminal_sound {c : Int} {n : Nat} {s : Shape} {j : Job} {f g : Nat}
    (cp : 0 < c) (init : deep (c+4) s) (book : Ledger c (seed s) n [] j f g)
    (done : terminal c j) (agree : j.lowLog = j.highLog) : Repeats (seed s) f g := by
  have walk := book.path
  have syn : Mark.crossings (c+4) n (seed s) = (Mark.crossings c n (seed s)).map pushHead :=
    signals_sync (walk.left.symm.trans (agree.trans walk.right))
  have initial : low c (seed s).head = true := decide_eq_true cp
  have white := deep_white init (Int.le_refl _)
  have zero5 := free_of_full (w:=f5) (fun u hu => (free_pair u hu).1) walk.free
  have zero10 := free_of_full (w:=f10) (fun u hu => (free_pair u hu).2) walk.free
  simp only [terminal,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq] at done
  have r : Ready (state [] j) := by rw [state_nil]; exact ready_sound done.2 _
  intro k
  rcases done.1.2 with left | right
  · have lowEnd : low c (Mark.run n (seed s)).head = true := by
      rw [walk.run]
      exact decide_eq_true ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp left).1).1)
    obtain ⟨finish,cost⟩ := Mark.pump f5 c n (seed s) initial lowEnd white syn k
    have ten := (Mark.pump f10 c n (seed s) initial lowEnd white syn k).2
    rw [walk.run] at finish
    refine ⟨_,⟨fixed_of_ready (transfer_left left finish r),?_⟩,?_,?_⟩
    · rw [hist,finish.1]; exact done.1.1
    · rw [cost,zero5,Nat.mul_zero,Nat.add_zero,book.five]
    · rw [ten,zero10,Nat.mul_zero,Nat.add_zero,book.ten]
  · have highEnd : low (c+4) (Mark.run n (seed s)).head = false := by
      rw [walk.run]
      exact decide_eq_false (Int.not_lt_of_ge
        ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp right).1).1))
    have align : Mark.crossings (c+4) n (seed s) =
        (Mark.crossings c n (seed s)).map (Mark.jumpHead 1) := syn
    have pair := Mark.pumpRight f5 1 c n (seed s) (by decide) initial highEnd white align k
    have ten := (Mark.pumpRight f10 1 c n (seed s) (by decide) initial highEnd white align k).2
    rw [Nat.mul_one,walk.run] at pair
    rw [Nat.mul_one] at ten
    have zero : Mark.wideCost f5 1 c n (seed s) = 0 := zero5
    have zero' : Mark.wideCost f10 1 c n (seed s) = 0 := zero10
    refine ⟨_,⟨fixed_of_ready (drop_pull (transfer_right right pair.1 r)),?_⟩,?_,?_⟩
    · exact (congrArg Head.hist pair.1.1).trans done.1.1
    · rw [pair.2,zero,Nat.mul_zero,Nat.add_zero,book.five]
    · rw [ten,zero',Nat.mul_zero,Nat.add_zero,book.ten]

theorem trace_sound {c : Int} {s : Shape} (cp : 0 < c) (init : deep (c+4) s)
    {j : Job} {n k f g : Nat} {fg : Nat × Nat}
    (book : Ledger c (seed s) n [] j f g) (ok : trace c k j f g = some fg) :
    Repeats (seed s) fg.1 fg.2 := by
  induction k generalizing j n f g with
  | zero => contradiction
  | succ k ih =>
    rw [trace] at ok
    split at ok
    · rename_i good
      split at ok
      · rename_i sync
        rw [Option.some.injEq] at ok
        subst fg
        exact terminal_sound cp init book good (beq_iff_eq.mp sync)
      · contradiction
    · split at ok
      · rename_i can
        exact ih (book.next can rfl) ok
      · contradiction

theorem primary_sound {s : Shape} {fg : Nat × Nat} (ok : primary s = some fg) :
    Repeats (seed s) fg.1 fg.2 := by
  rw [primary] at ok
  split at ok
  · rename_i startOk
    obtain ⟨fit,deepEnough⟩ := (Bool.and_eq_true _ _).mp startOk
    split at ok
    · cases ok
    · rename_i j f g found
      change prepare preSteps start 0 0 = some (j,f,g) at found
      have made := prepared deepEnough (Ledger.starting 22 s) found
      have hi : deep (22+4) s = true := by
        refine List.all_eq_true.mpr ?_
        intro p hp
        exact decide_eq_true (Int.le_trans (by decide : (22:Int)+4 ≤ 256)
          (of_decide_eq_true (List.all_eq_true.mp deepEnough p hp)))
      exact trace_sound (by decide) hi (made.laid fit) ok
  · contradiction

theorem alternate_sound {s : Shape} {c : Int} {fg : Nat × Nat}
    (ok : alternate s c = some fg) : Repeats (seed s) fg.1 fg.2 := by
  rw [alternate] at ok
  split at ok
  · rename_i startOk
    simp only [Bool.and_eq_true,decide_eq_true_eq] at startOk
    exact trace_sound startOk.1.2 startOk.2 ((Ledger.starting c s).laid startOk.1.1) ok
  · contradiction

end Langton.Exclusion.Cost
