import CornerCaps
import PlatformClock

/-! Completeness of the 28-endpoint rule, and the single additional
    optimum on the two-radius boundary where the value still works. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

def Samples (d : Array Card) :=
  (d.toList.any fun w => decide (w.code=0xB2F3 ∧ w.pos=(-92,-75) ∧
     w.fee=8605 ∧ w.a=34715)) = true ∧
  (d.toList.any fun w => decide (w.code=0x0CA3 ∧ w.pos=(20,-5) ∧
     w.fee=8630)) = true

structure Complete (d : Array Card) (h : Hint) : Prop extends Facts d h where
  suite : Checks
  rows : Samples d

def Beyond (B R r : Nat) := 3823 ≤ B ∧ 8885 ≤ R ∧ 6 ≤ r

def Recovered (B R r : Nat) := Region B R r ∨ Beyond B R r
def Accurate (B R r : Nat) := ValueRegion B R r ∨ Beyond B R r

def Extra (B R r : Nat) (s : Shape) (p : Site) (v : Nat) :=
  8605 ≤ B ∧ B ≤ 8716 ∧ 8885 ≤ R ∧ R ≤ 8886 ∧ r=6 ∧ v=34715 ∧ Rival s p

def Alternative (B R r : Nat) (s : Shape) (p : Site) (v : Nat) :=
  Reached B R r s p v ∨ (Extra B R r s p v ∧ v ∈ scores B R r)

theorem Complete.b2 {d h} (cert : Complete d h) {B R} (cost : 8605 ≤ B) (room : 92 ≤ R) :
    Point B R 6 (decoded 0xB2F3) (-92,-75) 34715 := by
  have t := cert.rows.1
  simp only [List.any_eq_true,decide_eq_true_eq] at t
  obtain ⟨w,mem,key,pos,fee,score⟩ := t
  rw [←key,←pos,←score]
  exact cert.good.physical mem w.root (by omega) (by rw [pos]; exact room)
    (by decide) (by decide)

theorem Complete.ca {d h} (cert : Complete d h) {B R} (cost : 8630 ≤ B) (room : 20 ≤ R) :
    Point B R 5 (decoded 0x0CA3) (20,-5) 8630 := by
  have t := cert.rows.2
  simp only [List.any_eq_true,decide_eq_true_eq] at t
  obtain ⟨w,mem,key,pos,fee⟩ := t
  rw [←key,←pos,←fee]
  exact cert.good.physical mem w.root (by omega) (by rw [pos]; exact room)
    (by decide) (by decide)

theorem Complete.approach {d h} (cert : Complete d h) {B R r s p v}
    (zone : Recovered B R r) (pt : Point B R r s p v) : Alternative B R r s p v := by
  by_cases ready : Region B R r
  · exact Or.inl (cert.suite.reach cert.prices ready pt)
  obtain ⟨paid,space,lo⟩ := zone.resolve_left ready
  have high : r ≤ 10 ∧ B ≤ 8716 := by unfold Region at ready; omega
  rcases cert.cases pt.1.1 p with base|short|deep
  · obtain ⟨low,small,hit⟩ := cert.capped lo high.1 base pt
    by_cases light : B ≤ 5348
    · have entry := short_hit cert.short 4 3538 (B:=B) (R:=R) (r:=r)
        (by exact Nat.le_trans (by decide) paid) (by exact Nat.le_trans (by decide) space) (by omega)
      have win := lift_short cert.short (by omega) entry ⟨_,_,rfl,rfl⟩
      exact Or.inl (Platform.lower_offer win (Nat.lt_of_le_of_lt (low light)
        (strict_low cert.prices lo high.1)) _ _)
    have entry := short_hit cert.short 6 4372 (B:=B) (R:=R) (r:=r)
       (by rw [show shortRoot 6=976 by decide]; omega)
       (by exact Nat.le_trans (by decide) space) (by omega)
    have win := lift_short cert.short (by omega) entry ⟨_,_,rfl,rfl⟩
    have weak := (small_six cert.prices lo high.1).1
    by_cases beaten : v < shortValue 6 4372 r
    · exact Or.inl (Platform.lower_offer win beaten _ _)
    have same := only_six cert.prices lo high.1 (by omega)
    have extra := hit (by omega)
    have place : R ≤ 8886 := by unfold Region at ready; omega
    have value : v=34715 := by rw [show v=peak r by omega,same]; rfl
    obtain ⟨u,member,le⟩ := win.under
    by_cases eq : v=u
    · exact Or.inr ⟨⟨extra.1,high.2,space,place,same,value,extra.2⟩,eq.symm ▸ member⟩
    · exact Or.inl (Or.inr ⟨_,member,by omega⟩)
  · exact Or.inl (lift_short cert.short (by omega) pt short)
  · exact Or.inl (lift_deep cert.long (by omega) pt deep)

theorem Complete.accurate {d h} (cert : Complete d h) {B R r v}
    (zone : Accurate B R r) : Optimum B R r v ↔ Best (scores B R r) v := by
  rcases zone with ready|outside
  · exact cert.suite.values cert.prices ready
  obtain ⟨fee,space,lo⟩ := outside
  have afford (t : Nat) (m : t ∈ scores B R r) :=
    cert.suite.indexed fee (by omega) (by omega) m
  have upper (s : Shape) (p : Site) (t : Nat) (pt : Point B R r s p t) :
      ∃ u ∈ scores B R r, t ≤ u := by
    rcases cert.approach (Or.inr ⟨fee,space,lo⟩) pt with win|⟨_,yes⟩
    · exact win.under
    · exact ⟨t,yes,Nat.le_refl _⟩
  constructor
  · rintro ⟨⟨s,p,pt⟩,best⟩
    have le (t : Nat) (m : t ∈ scores B R r) : t ≤ v := by
      obtain ⟨x,y,seen⟩ := afford t m
      exact best _ _ _ seen
    obtain ⟨u,mem,low⟩ := upper s p _ pt
    have eq := Nat.le_antisymm (le u mem) low
    exact ⟨eq ▸ mem,le⟩
  · rintro ⟨hit,le⟩
    refine ⟨afford v hit,?_⟩
    intro s p t pt
    obtain ⟨u,mem,low⟩ := upper s p t pt
    exact Nat.le_trans low (le u mem)

theorem Complete.recovered {d h} (cert : Complete d h) {B R r v}
    (zone : Recovered B R r) (best : Optimum B R r v) (s : Shape) (p : Site) :
    Point B R r s p v ↔ Platform.Listed B R r s p v ∨ Extra B R r s p v := by
  have acc : Accurate B R r := zone.imp Or.inl id
  have pa : 3823 ≤ B ∧ 1664 ≤ R ∧ 5 ≤ r := by
    unfold Accurate ValueRegion Region Beyond at acc; omega
  constructor
  · intro pt
    rcases cert.approach zone pt with (yes|⟨t,mem,high⟩)|⟨more,_⟩
    · exact Or.inl yes
    · have := ((cert.accurate acc).mp best).2 t mem; omega
    · exact Or.inr more
  · rintro (hit|⟨fee,_,room,_,rfl,rfl,rfl,rfl⟩)
    · exact cert.suite.realized pa.1 pa.2.1 pa.2.2 hit
    · exact cert.b2 fee (by omega)

end Langton.Exclusion.Radius.Joint.Corner
