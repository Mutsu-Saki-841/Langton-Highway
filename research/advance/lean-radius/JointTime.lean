import JointEquality

/-! At a sufficiently wide window the defect count equals the
    earliest permanent entry. The argument uses no finite support:
    any trajectory with a known least entry has this property. -/

namespace Langton.Exclusion.Radius.Joint
open Factor Motif

theorem full_count {s : State} {e r : Nat} (time : Onset s e) (late : e+104 ≤ r) :
    Count r s e := by
  have all (i : Nat) (early : i < e) : missing s r i = true := by
    cases h : missing s r i
    case true => rfl
    have bad : missing s (104+(r-104)) i = false := by
      rwa [show 104+(r-104)=r by omega]
    have := ending_bound time.1 time.2 early bad
    omega
  have total (n : Nat) (le : n ≤ e) : defects s r n = n := by
    induction n with
    | zero => rfl
    | succ n ih =>
      rw [Cost.defects_add,ih (by omega),if_pos (all n (by omega))]
  have obs := count_at time.1 r
  rwa [total e (Nat.le_refl _)] at obs

def ceiling (B R : Nat) :=
  max (138600*x B R) (max (6912*y B R) (65520*(slots B * R)))

def timed (B R : Nat) (s : Shape) (p : Site) (e : Nat) :=
  Placement R s p ∧ (∃ f ≤ B, Count 5 (boardAt s p) f) ∧ Onset (boardAt s p) e

def TimeBest (B R e : Nat) :=
  (∃ s p, timed B R s p e) ∧ ∀ s p t, timed B R s p t → t ≤ e

theorem TimeBest.unique {B R e v} (a : TimeBest B R e) (b : TimeBest B R v) : e = v := by
  obtain ⟨s,p,f⟩ := a.1
  obtain ⟨t,q,g⟩ := b.1
  exact Nat.le_antisymm (b.2 _ _ _ f) (a.2 _ _ _ g)

theorem ceiling_long (B R : Nat) : 6912*y B R ≤ ceiling B R :=
  Nat.le_trans (Nat.le_max_left _ _) (Nat.le_max_right _ _)

theorem ceiling_delay (B R : Nat) : 65520*(slots B * R) ≤ ceiling B R :=
  Nat.le_trans (Nat.le_max_right _ _) (Nat.le_max_right _ _)

theorem ceiling_short (B R : Nat) : 138600*x B R ≤ ceiling B R := Nat.le_max_left _ _

theorem ceiling_bound (B R : Nat) : ceiling B R ≤ 435456*R := by
  have cap := Nat.mul_le_mul_right R (slots_le B)
  unfold ceiling x y; omega

theorem ceiling_mono {a b u v : Nat} (lo : a ≤ b) (hi : u ≤ v) :
    ceiling a u ≤ ceiling b v := by
  have z := Nat.mul_le_mul (slots_mono lo) hi
  unfold ceiling x y; omega

theorem centre_final {B R r : Nat} (large : 104 ≤ r) (late : 52*R ≤ r) :
    centre B R r = ceiling B R := by
  rw [centre,short,long,delay,large_rate (by omega),Plus.growth_wide large,
    Nat.min_eq_right late,Nat.mul_left_comm (slots B) 52 R]
  unfold ceiling x y; omega

theorem Tests.delay_cap (ok : Tests) {B R e s p} (h : timed B R s p e) :
    1260*e ≤ upperError+ceiling B R := by
  let r := e+104+52*R
  have late : e+104 ≤ r := by unfold r; omega
  have bound := (ok.pointwise (r:=r) (B:=B) (R:=R) (s:=s) (p:=p) (u:=e)
    (by omega) ⟨h.1,h.2.1,full_count h.2.2 late⟩).1
  rwa [centre_final (by omega) (by unfold r; omega)] at bound

def settle (R : Nat) := 300288+346*R

theorem Tests.stabilizes (ok : Tests) {B R r s p v} (large : settle R ≤ r) :
    Point B R r s p v ↔ timed B R s p v := by
  have uniform {e : Nat} (z : timed B R s p e) : e+104 ≤ r := by
    have := ok.delay_cap z
    have := ceiling_bound B R
    unfold upperError at *
    unfold settle at large
    omega
  constructor
  · rintro ⟨mem,paid,actual⟩
    obtain ⟨e,time⟩ := (ok.scope.area.base.every mem.1 p).1
    have h : timed B R s p e := ⟨mem,paid,time⟩
    rwa [count_unique r _ _ _ actual (full_count time (uniform h))]
  · exact fun h => ⟨h.1,h.2.1,full_count h.2.2 (uniform h)⟩

theorem Tests.stable_opt (ok : Tests) {B R r v} (large : settle R ≤ r) :
    Optimum B R r v ↔ TimeBest B R v := by
  unfold Optimum TimeBest
  simp only [ok.stabilizes large]

theorem Tests.times (ok : Tests) (B R : Nat) : ∃ e, TimeBest B R e := by
  obtain ⟨e,win⟩ := opt_exists ok.scope.area.base ok.base B R (r:=settle R)
    (by unfold settle; omega)
  exact ⟨e,(ok.stable_opt (Nat.le_refl _)).mp win⟩

theorem Tests.time_lower (ok : Tests) {B R e} (win : TimeBest B R e) :
    ceiling B R ≤ 1260*e+lowerError := by
  have price := (ok.stable_opt (r:=settle R) (Nat.le_refl _)).mpr win
  have h := ok.lower (by unfold settle; omega) price
  rwa [centre_final (by unfold settle; omega) (by unfold settle; omega)] at h

end Langton.Exclusion.Radius.Joint
