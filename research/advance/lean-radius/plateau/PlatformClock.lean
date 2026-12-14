import PlatformRule
import PlatformTime

/-! For optimal entry times eleven scores suffice. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Curves

def timeScore (B R : Nat) (j : Fin 10) := Law.time (j.val + deepLast B R j*10)
def times (B R : Nat) :=
  Clock.Ytime R ::
    ((List.finRange 10).filter (fun j => decide (rootPrice j ≤ B))).map (timeScore B R)

def TimeList (B R : Nat) (s : Shape) (p : Site) (e : Nat) :=
  (SixHit R s p ∧ e = Clock.Ytime R) ∨
  (∃ j, rootPrice j ≤ B ∧ s = champion ∧
    p = Deep.boxAnchor (j.val+deepLast B R j*10) ∧ e = timeScore B R j)

theorem eleven (B R : Nat) : (times B R).length ≤ 11 := by
  have lim := List.length_filter_le
    (fun j : Fin 10 => decide (rootPrice j ≤ B)) (List.finRange 10)
  simp only [times,List.length_cons,List.length_map,List.length_finRange] at *
  omega

theorem time_mem {B R e : Nat} :
    e ∈ times B R ↔ e = Clock.Ytime R ∨ ∃ j, rootPrice j ≤ B ∧ e = timeScore B R j := by
  simp [times,eq_comm]

theorem Checks.physical_time (ok : Checks) {B R s p e} (cost : 3823 ≤ B) (room : 1396 ≤ R)
    (seen : TimeList B R s p e) : timed B R s p e := by
  rcases seen with ⟨⟨rfl,rfl⟩,rfl⟩|⟨j,cheap,rfl,rfl,rfl⟩
  · exact ok.six_time_at cost (by omega)
  · have h := placed ok.base.long (j.val+deepLast B R j*10) 5 (B:=B) (R:=R)
      (by rw [deep_fee]; unfold deepLast; omega) (by unfold deepLast; omega)
    refine ⟨h.1,h.2.1,?_⟩
    rw [deep_at]
    have t := Deep.exact_all (j.val+deepLast B R j*10)
    exact ⟨t.1,t.2.1⟩

theorem Checks.occurs (ok : Checks) {B R e} (cost : 3823 ≤ B) (room : 1396 ≤ R)
    (mem : e ∈ times B R) : ∃ s p, timed B R s p e := by
  have listed : ∃ s p, TimeList B R s p e := by
    rcases time_mem.mp mem with h|⟨j,cheap,h⟩
    · exact ⟨_,_,Or.inl ⟨⟨rfl,rfl⟩,h⟩⟩
    · exact ⟨_,_,Or.inr ⟨j,cheap,rfl,rfl,h⟩⟩
  obtain ⟨s,p,hit⟩ := listed
  exact ⟨s,p,ok.physical_time cost room hit⟩

theorem Checks.clock_order (ok : Checks) {B R s p e} (cost : 3823 ≤ B) (room : 1396 ≤ R)
    (pt : timed B R s p e) : TimeList B R s p e ∨ ∃ v ∈ times B R, e < v := by
  have early : e < Clock.Ytime R → TimeList B R s p e ∨ ∃ v ∈ times B R, e < v :=
    fun lt => Or.inr ⟨_,time_mem.mpr (Or.inl rfl),lt⟩
  rcases ok.cases pt.1.1 p with ⟨_,small|⟨rfl,k,rfl⟩⟩|⟨j,k,rfl,rfl⟩|⟨a,rfl,rfl⟩
  · let r := e+104+52*R
    have fee := full_count pt.2.2 (r:=r) (by unfold r; omega)
    have ticket := small R r pt.1.2 (by unfold r; omega) _ fee
    have lower := ticket.lower (by unfold r; omega)
    have bound := Nat.lt_of_lt_of_le lower (Y_base (by omega : 140 ≤ R) r)
    rw [Clock.six_late (by unfold n r; omega)] at bound
    exact early bound
  · have le := six_index pt.1.2
    have alt := ok.six_time cost (R:=R) (k:=k) (by unfold n at le; omega)
    have eq := onset_unique _ _ _ pt.2.2 alt.2.2
    rcases Nat.eq_or_lt_of_le le with hit|lt
    · subst k
      exact Or.inl (Or.inl ⟨⟨rfl,rfl⟩,eq⟩)
    · exact early (by unfold Clock.Ytime; omega)
  · have e1 := pt.2.2
    rw [short_board] at e1
    have atMost := e1.2 _ (Short.exact_all j k).1
    have maxTime : ∀ z : Fin 17, (Short.row z).e ≤ 49799 := by decide +kernel
    have := maxTime j
    have indexed := short_index pt.1.2
    unfold Short.E at atMost
    exact early (by unfold Clock.Ytime n; omega)
  · obtain ⟨j,k,rfl⟩ := Law.decompose a
    obtain ⟨⟨_,inside⟩,⟨f,allowed,fee⟩,clock⟩ := pt
    rw [deep_radius] at inside
    have pay := count_unique _ _ _ _ fee (deep_cost ok.base.long _)
    rw [deep_fee] at pay
    rw [deep_at] at clock
    have h := Deep.exact_all (j.val+k*10)
    have eq : e = Law.time (j.val+k*10) := onset_unique _ _ _ clock ⟨h.1,h.2.1⟩
    have base : rootPrice j ≤ B := by omega
    have pos : k ≤ deepLast B R j := by unfold deepLast; omega
    rcases Nat.eq_or_lt_of_le pos with hit|below
    · rw [hit] at eq ⊢
      exact Or.inl (Or.inr ⟨j,base,rfl,rfl,eq⟩)
    · refine Or.inr ⟨_,time_mem.mpr (Or.inr ⟨j,base,rfl⟩),?_⟩
      rw [eq,timeScore,Law.time_step,Law.time_step]
      omega

theorem Checks.time_values (ok : Checks) {B R e} (cost : 3823 ≤ B) (room : 1396 ≤ R) :
    TimeBest B R e ↔ Best (times B R) e := by
  have mem {s p t} (seen : TimeList B R s p t) : t ∈ times B R := by
    rcases seen with ⟨_,h⟩|⟨j,b,_,_,h⟩
    · exact time_mem.mpr (Or.inl h)
    · exact time_mem.mpr (Or.inr ⟨j,b,h⟩)
  constructor
  · rintro ⟨⟨s,p,pt⟩,best⟩
    have limit (v : Nat) (member : v ∈ times B R) : v ≤ e := by
      obtain ⟨t,q,h⟩ := ok.occurs cost room member
      exact best _ _ _ h
    refine ⟨?_,limit⟩
    rcases ok.clock_order cost room pt with hit|⟨v,seen,lt⟩
    · exact mem hit
    · have := limit _ seen; omega
  · rintro ⟨member,le⟩
    refine ⟨ok.occurs cost room member,?_⟩
    intro s p t hit
    rcases ok.clock_order cost room hit with inList|⟨v,seen,lt⟩
    · exact le _ (mem inList)
    · exact Nat.le_trans (Nat.le_of_lt lt) (le _ seen)

theorem Checks.time_list (ok : Checks) {B R e} (cost : 3823 ≤ B) (room : 1396 ≤ R)
    (best : TimeBest B R e) (s : Shape) (p : Site) :
    timed B R s p e ↔ TimeList B R s p e := by
  constructor
  · intro pt
    rcases ok.clock_order cost room pt with done|⟨v,mem,lt⟩
    · exact done
    · have := ((ok.time_values cost room).mp best).2 _ mem; omega
  · exact ok.physical_time cost room

end Langton.Exclusion.Radius.Joint.Platform
