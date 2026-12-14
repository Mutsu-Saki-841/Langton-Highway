import JointClockLower
import JointTieFamilies

/-! Transfer the arithmetic interval tests to actual optimal
    placements. The equality predicates below include optimality. -/

namespace Langton.Exclusion.Radius.Joint

theorem Detailed.delay_interval (ok : Detailed) {B R e : Nat} (win : TimeBest B R e) :
    ceiling B R = 1260*e + lowerError ↔
      ∃ K, 432 ≤ K ∧ B = 63*K+11 ∧ 20*K+4 ≤ R ∧ R ≤ Interval.lastTime K := by
  rw [Clock.equality ok win]
  constructor
  · rintro ⟨K,large,budget,room,a,b⟩
    exact ⟨K,large,budget,room,(Interval.time_cut large).mp ⟨a,b⟩⟩
  · rintro ⟨K,large,budget,room,le⟩
    exact ⟨K,large,budget,room,(Interval.time_cut large).mpr le⟩

theorem Detailed.delay_only (ok : Detailed) {K R : Nat} (large : 432 ≤ K)
    (room : 20*K+4 ≤ R) (le : R ≤ Interval.lastTime K) :
    TimeBest (63*K+11) R (H K) ∧ ceiling (63*K+11) R = 1260*H K+lowerError ∧
      (∀ s p, timed (63*K+11) R s p (H K) ↔ DeepHit K s p) := by
  obtain ⟨a,b⟩ := Interval.time_strict large le
  have low : Clock.Ytime R < H K := a
  have fast : Clock.Utime R < H K := b
  have h := Clock.on_grid ok large rfl room (Nat.le_of_lt low) (Nat.le_of_lt fast)
  refine ⟨h.1,h.2.1,?_⟩
  intro s p
  rw [h.2.2,Clock.Catalogue]
  simp only [Nat.ne_of_lt low,Nat.ne_of_lt fast,and_false,or_false]

theorem Detailed.interval (ok : Detailed) {B R r v : Nat} (lo : 5 ≤ r)
    (win : Optimum B R r v) :
    centre B R r = 1260*v + lowerError ↔
      ∃ K, 432 ≤ K ∧ B = 63*K+11 ∧ Interval.onGrid K R r := by
  rw [ok.equality lo win]
  constructor
  · rintro ⟨K,large,budget,room,late,a,b⟩
    exact ⟨K,large,budget,room,late,(Interval.test large).mp ⟨a,b⟩⟩
  · rintro ⟨K,large,budget,room,late,le⟩
    exact ⟨K,large,budget,room,late,(Interval.test large).mpr le⟩

theorem Detailed.at_interval (ok : Detailed) {K R r : Nat} (large : 432 ≤ K)
    (mem : Interval.onGrid K R r) :
    Optimum (63*K+11) R r (H K) ∧ centre (63*K+11) R r = 1260*H K+lowerError ∧
      (∀ s p, Point (63*K+11) R r s p (H K) ↔ Catalogue K R r s p) := by
  obtain ⟨a,b⟩ := (Interval.test large).mpr mem.2.2
  exact ok.on_grid large rfl mem.1 mem.2.1 a b

/-- A physical additional optimizer on the lower equality surface.
    The Boolean selects the 597F ordinary endpoint (true) or 6E3E (false). -/
def Sharing (ordinary : Bool) (K R r : Nat) :=
  5 ≤ r ∧ ∃ v, Optimum (63*K+11) R r v ∧ centre (63*K+11) R r = 1260*v+lowerError ∧
    ∃ s p, Point (63*K+11) R r s p v ∧ (if ordinary then SixHit R s p else ShortHit R s p)

theorem extra_key {ordinary : Bool} {K R r : Nat} :
    (∃ s p, Catalogue K R r s p ∧ (if ordinary then SixHit R s p else ShortHit R s p)) ↔
      (if ordinary then Interval.six K R r else Interval.quick K R r) := by
  have a : champion ≠ decoded 0x597F := by decide
  have b : champion ≠ decoded 0x6E3E := by decide
  have c : decoded 0x597F ≠ decoded 0x6E3E := by decide
  cases ordinary
  · constructor
    · rintro ⟨s,p,cat,⟨rfl,rfl⟩⟩
      rcases cat with h | h | h
      · exact False.elim (b h.1.symm)
      · exact False.elim (c h.1.1.symm)
      · exact h.2
    · intro yes
      exact ⟨_,_,Or.inr (Or.inr ⟨⟨rfl,rfl⟩,yes⟩),⟨rfl,rfl⟩⟩
  · constructor
    · rintro ⟨s,p,cat,⟨rfl,rfl⟩⟩
      rcases cat with h | h | h
      · exact False.elim (a h.1.symm)
      · exact h.2
      · exact False.elim (c h.1.1)
    · intro yes
      exact ⟨_,_,Or.inr (Or.inl ⟨⟨rfl,rfl⟩,yes⟩),⟨rfl,rfl⟩⟩

theorem Detailed.sharing (ok : Detailed) (ordinary : Bool) {K R r : Nat} (large : 432 ≤ K) :
    Sharing ordinary K R r ↔ Interval.onGrid K R r ∧
      (if ordinary then Interval.six K R r else Interval.quick K R r) := by
  constructor
  · rintro ⟨lo,v,win,eq,s,p,point,extra⟩
    obtain ⟨j,_,size,mem⟩ := (ok.interval lo win).mp eq
    rw [show j=K by omega] at mem
    obtain ⟨attained,_,cat⟩ := ok.at_interval large mem
    exact ⟨mem,extra_key.mp ⟨s,p,(cat s p).mp ((win.unique attained) ▸ point),extra⟩⟩
  · rintro ⟨mem,yes⟩
    obtain ⟨attained,eq,cat⟩ := ok.at_interval large mem
    obtain ⟨s,p,hit,flag⟩ := extra_key.mpr yes
    have late : 1040*K+182 ≤ r := mem.2.1
    exact ⟨by omega,_,attained,eq,s,p,(cat s p).mpr hit,flag⟩

theorem Detailed.start (ok : Detailed) (ordinary : Bool) {K : Nat} (large : 432 ≤ K) :
    (∃ R r, Sharing ordinary K R r) ↔ (if ordinary then 442 else 460) ≤ K := by
  simp only [ok.sharing ordinary large]
  cases ordinary
  · exact Interval.quick_start large
  · exact Interval.six_start large

theorem Detailed.last_pair (ok : Detailed) {K R r : Nat} (large : 432 ≤ K)
    (hit : Sharing true K R r ∨ Sharing false K R r) (S : Nat) :
    (Sharing true K S r ∨ Sharing false K S r) ↔
      S = Interval.last K r ∨ S+1 = Interval.last K r := by
  have both (p : Nat) :
      (Sharing true K p r ∨ Sharing false K p r) ↔
        (Interval.onGrid K p r ∧ (Interval.six K p r ∨ Interval.quick K p r)) := by
    rw [ok.sharing true large,ok.sharing false large]
    simp only [if_true,Bool.false_eq_true,if_false,and_or_left]
  obtain ⟨mem,tie⟩ := (both R).mp hit
  rw [both S]
  exact Interval.twin large mem tie S

end Langton.Exclusion.Radius.Joint
