import ExBandCheck

/-! A pure-kernel positive argument for the connected threshold.
    A single paid start in the copied strip suffices. Exact onset and
    all additional statistics of the original family are not needed. -/

namespace Langton.Exclusion.Ledger
open White

theorem final_state : run 22880 seed1176 = unpack snap22880.1 := by
  have e := all.1
  rw [initial_state] at e
  exact e

set_option maxHeartbeats 900000 in
theorem synchronized : crossings 26 22880 seed1176 =
    (crossings 22 22880 seed1176).map pushHead := by
  have lowLog := all.2.1
  have highLog := all.2.2
  rw [initial_state] at lowLog highLog
  simp only [initial,List.map_nil,List.append_nil] at lowLog highLog
  apply List.reverse_inj.mp
  rw [←List.map_reverse,highLog,lowLog]
  decide +kernel

private theorem weight_ge (f : State → Nat) {n i : Nat} (s : State) (hi : i < n) :
    f (run i s) ≤ weight f n s := by
  induction i generalizing n s with
  | zero =>
    cases n with
    | zero => omega
    | succ n => simp [run,weight]
  | succ i ih =>
    cases n with
    | zero => omega
    | succ n =>
      rw [run,weight]
      exact Nat.le_trans (ih (step s) (by omega)) (Nat.le_add_left _ _)

private def price (s : State) : Nat :=
  if low 26 s.head && !(low 22 s.head) then fee Motif.pay s else 0

theorem paid : 1 ≤ stripCost Motif.pay 22 22880 seed1176 := by
  have e := early.1
  rw [initial_state] at e
  have hit : price (run 21752 seed1176) = 1 := by
    rw [e]
    decide +kernel
  exact Nat.le_trans (Nat.le_of_eq hit.symm) (weight_ge price (n:=22880) _ (by decide))

private theorem sample_end : ∀ r ∈ lanes 0, ∀ k : Fin 4,
    (unpack snap22880.1).tape (plus (-10,26) (rayPos 0 r.1 k.val)) = colour r k.val := by
  decide +kernel

private theorem clearance :
    ∀ r ∈ lanes 0, -8 ≤ r.1.1 ∧ -1 ≤ r.1.2 := by decide

theorem ready_end : Ready (unpack snap22880.1) := by
  change 0 < 4 ∧ ∀ r ∈ lanes 0, ∀ n,
    (unpack snap22880.1).tape (plus (-10,26) (rayPos 0 r.1 n)) = colour r n
  refine ⟨by decide,?_⟩
  intro r hr n
  by_cases early : n < 4
  · exact sample_end r hr ⟨n,early⟩
  have bounds := clearance r hr
  have miss : ¬ within (plus (-10,26) (rayPos 0 r.1 n)) := by
    simp [within,plus,rayPos,vy]
    omega
  change White.read snap22880.1.2.2.2 _ = _
  rw [White.read,if_neg miss]
  match n with
  | 0 | 1 => omega
  | _+2 => rfl

theorem transfer {s : State} (ok : LeftAgree 22 s (unpack snap22880.1)) : Ready s := by
  unfold Ready
  rw [ok.1]
  refine ⟨ready_end.1,?_⟩
  intro r hr n
  refine (ok.2 _ ?_).trans (ready_end.2 r hr n)
  change height (plus (-10,26) (rayPos 0 r.1 n)) < 22
  have bounds := clearance r hr
  simp [height,plus,rayPos,vx,vy]
  omega

def stop (k : Nat) : Nat := 22880 + k * stripSteps 22 22880 seed1176

/-- Every copy contributes at least one 01010. The display time is
    a certified entry, which need not be the earliest one. -/
theorem family_grows (k : Nat) :
    StandardFrom (family k) (stop k) ∧
    ∀ r, 5 ≤ r → k ≤ Motif.defects (family k) r (stop k) := by
  have last : low 22 (run 22880 seed1176).head = true := by rw [final_state]; decide
  obtain ⟨finish,charge⟩ := pump Motif.pay 22 22880 seed1176 (by decide) last
    replay1176_white synchronized k
  rw [final_state] at finish
  constructor
  · refine ⟨0,?_⟩
    intro i
    rw [Nat.zero_add,Windows.run_split]
    exact Guide.forever (transfer finish) i
  · intro r long
    apply Nat.le_trans _ (Motif.count_le _ _ _ long)
    rw [←Motif.cost_count _ _ rfl,Motif.cost_add]
    unfold stop family
    rw [charge]
    have le := Nat.mul_le_mul_left k paid
    rw [Nat.mul_one] at le
    omega

end Langton.Exclusion.Ledger
