import RadiusCompetition
import ExCostClock

/-! Statements about complete infinite trajectories. The time is the
    least permanent entry; a defect count is the eventual constant of
    the counts over the first n starting positions. -/

namespace Langton.Exclusion.Radius
open Motif

abbrev Metric := State → Nat → Prop
abbrev Onset := Cost.First

def Count (r : Nat) (s : State) (v : Nat) : Prop :=
  ∃ m, ∀ n ≥ m, defects s r n = v

theorem count_at {s e} (std : StandardFrom s e) (r : Nat) :
    Count r s (defects s r e) := ⟨e,fun n hi => defects_stable s r e n std hi⟩

theorem Count.eq {s e r v} (h : Count r s v) (std : StandardFrom s e) :
    v = defects s r e := by
  obtain ⟨m,all⟩ := h
  rw [←all (e+m) (by omega),defects_stable _ _ _ _ std (by omega)]

def UniqueValue (metric : Metric) := ∀ s a b, metric s a → metric s b → a = b

theorem onset_unique : UniqueValue Onset :=
  fun _ _ _ a b => Nat.le_antisymm (a.2 _ b.1) (b.2 _ a.1)

theorem count_unique (r : Nat) : UniqueValue (Count r) := by
  rintro _ _ _ ⟨i,h⟩ ⟨j,k⟩
  exact (h (i+j) (by omega)).symm.trans (k _ (by omega))

def Maximum (R : Nat) (metric : Metric) (v : Nat) : Prop :=
  (∃ s p, Placement R s p ∧ metric (boardAt s p) v) ∧
  ∀ s p, Placement R s p → ∀ u, metric (boardAt s p) u → u ≤ v

def Maximizer (R : Nat) (metric : Metric) (s : Shape) (p : Site) : Prop :=
  Placement R s p ∧ ∃ v, Maximum R metric v ∧ metric (boardAt s p) v

structure UniqueAt (R : Nat) (metric : Metric) (v : Nat) (s : Shape) (p : Site) : Prop where
  member : Placement R s p
  value : metric (boardAt s p) v
  strict : ∀ t b, Placement R t b → ¬(t = s ∧ b = p) →
    ∀ u, metric (boardAt t b) u → u < v

theorem Maximum.unique {R f a b} (h : Maximum R f a) (g : Maximum R f b) : a = b := by
  obtain ⟨s,p,x,u⟩ := h.1
  obtain ⟨t,q,y,v⟩ := g.1
  exact Nat.le_antisymm (g.2 _ _ x _ u) (h.2 _ _ y _ v)

theorem UniqueAt.maximum {R f v s p} (h : UniqueAt R f v s p) (single : UniqueValue f) :
    Maximum R f v := by
  refine ⟨⟨s,p,h.member,h.value⟩,?_⟩
  intro t b mem u realized
  by_cases eq : t = s ∧ b = p
  · obtain ⟨rfl,rfl⟩ := eq
    exact Nat.le_of_eq (single _ _ _ realized h.value)
  exact Nat.le_of_lt (h.strict _ _ mem eq _ realized)

theorem UniqueAt.unique {R f v s p t b} (h : UniqueAt R f v s p)
    (winner : Maximizer R f t b) : t = s ∧ b = p := by
  obtain ⟨mem,w,large,present⟩ := winner
  apply Classical.byContradiction
  intro other
  exact Nat.not_lt_of_ge (large.2 _ _ h.member _ h.value) (h.strict _ _ mem other _ present)

theorem champion_first (q : Nat) :
    Onset (boardAt champion (position q)) (Law.topTime q) := by
  rw [winner_state,←Law.win_time]
  have h := Deep.exact_all (Law.win q)
  exact ⟨h.1,h.2.1⟩

theorem Law.LongChecked.champion_count (ok : Law.LongChecked) (q r : Nat) :
    Count r (boardAt champion (position q)) (Law.top q r) := by
  rw [winner_state,Law.top,←Law.price_exact ok]
  exact count_at (Deep.exact_all _).1 _

theorem Evidence.every (ok : Evidence) {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    (∃ e, Onset (boardAt s p) e) ∧ ∀ r, ∃ v, Count r (boardAt s p) v := by
  have standard : ∃ n, StandardFrom (boardAt s p) n := by
    rcases ok.comparison shape (p:=p) (q:=35+radius p) (by omega) (by omega) with chosen|later
    · rw [chosen.1,chosen.2]
      exact ⟨_,(champion_first _).1⟩
    · obtain ⟨n,good,_⟩ := later
      exact ⟨n,good⟩
  obtain ⟨n,start⟩ := standard
  refine ⟨?_,fun r => ⟨_,count_at start r⟩⟩
  have least (m : Nat) (found : ∃ i ≤ m, StandardFrom (boardAt s p) i) :
      ∃ e, Onset (boardAt s p) e := by
    induction m with
    | zero =>
      obtain ⟨i,h,g⟩ := found
      exact ⟨i,g,fun _ _ => by omega⟩
    | succ m ih =>
      by_cases early : ∃ i ≤ m, StandardFrom (boardAt s p) i
      · exact ih early
      obtain ⟨i,h,g⟩ := found
      refine ⟨i,g,?_⟩
      intro j hj
      exact Nat.le_of_not_gt (fun cut => early ⟨j,by omega,hj⟩)
  exact least n ⟨n,Nat.le_refl _,start⟩

theorem Evidence.onset (ok : Evidence) (R : Nat) (large : 864 ≤ R) :
    UniqueAt R Onset (Law.topTime (index R)) champion (position (index R)) := by
  refine ⟨winner_mem _ (by omega),champion_first _,?_⟩
  intro t b mem other u val
  obtain ⟨e,h,lt,_⟩ := ok.loses mem large other
  exact Nat.lt_of_le_of_lt (val.2 e h) lt

theorem Evidence.joint (ok : Evidence) (R : Nat) (large : 1664 ≤ R) :
    UniqueAt R Onset (Law.topTime (index R)) champion (position (index R)) ∧
    ∀ r, 5 ≤ r → UniqueAt R (Count r) (Law.top (index R) r) champion (position (index R)) := by
  refine ⟨ok.onset R (by omega),?_⟩
  intro r lo
  refine ⟨winner_mem _ (by omega),ok.long.champion_count _ _,?_⟩
  intro t b mem other u val
  obtain ⟨e,std,_,_,less⟩ := ok.loses mem (by omega) other
  rw [val.eq std]
  exact less (by unfold index; omega) r lo

end Langton.Exclusion.Radius
