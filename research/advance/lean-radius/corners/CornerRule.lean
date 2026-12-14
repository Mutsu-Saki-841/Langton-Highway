import CornerRows

/-! Exact optimization from the verified card list and the growing
    families, for all two-parameter queries at widths 5 through 10.
    At width 5 only values and one witness are asserted. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

structure Facts (d : Array Card) (h : Hint) : Prop extends Evidence d h where
  short : ShortProfiles
  prices : Prices
  long : Law.LongChecked

theorem Backed.cover {d B R r v s p} (ok : Backed d)
    (lo : 5 ≤ r) (hi : r ≤ 10)
    (part : Covered d s p) (pt : Point B R r s p v) :
    CanCover d B R r s p v := by
  obtain ⟨⟨_,inside⟩,⟨f,budget,fee⟩,bill⟩ := pt
  rcases part with lower|⟨w,mem,owns⟩
  · obtain ⟨w,mem,price,room,high⟩ := lower r lo hi f v fee bill
    exact Or.inr ⟨_,menu_iff.mpr (Or.inl ⟨w,mem,by omega,by omega,rfl⟩),high⟩
  · have rule := (ok.card mem owns).2.2
    have fixed : f = w.fee := count_unique _ _ _ _ fee (rule 5 (by decide) (by decide))
    have value := count_unique _ _ _ _ bill (rule r lo hi)
    exact Or.inl (Or.inl ⟨w,mem,by omega,inside,owns,value⟩)

theorem Facts.cover {d h B R r v s p} (ok : Facts d h) (lo : 5 ≤ r) (hi : r ≤ 10)
    (pt : Point B R r s p v) : CanCover d B R r s p v := by
  rcases ok.cases pt.1.1 p with base|⟨j,k,rfl,rfl⟩|⟨a,rfl,rfl⟩
  · exact ok.good.cover lo hi base pt
  · obtain ⟨⟨_,room⟩,⟨f,low,paid⟩,bill⟩ := pt
    rw [short_board] at paid bill
    rw [short_distance] at room
    have eq := count_unique _ _ _ _ paid (short_cost j k)
    have final := count_unique _ _ _ _ bill (short_bill ok.short j k lo)
    have enabled : shortAllowed B R j := ⟨by omega,by omega⟩
    have le : k ≤ shortLast B R j := by unfold shortLast; omega
    rcases Nat.eq_or_lt_of_le le with hit|below
    · rw [hit] at final ⊢
      have key := raw_short ok.short ok.prices (B:=B) (R:=R) j lo hi
      exact Or.inl (Or.inr (Or.inl ⟨j,enabled,rfl,rfl,final.trans key⟩))
    · refine Or.inr ⟨_,menu_iff.mpr (Or.inr (Or.inl ⟨j,enabled,rfl⟩)),Or.inl ?_⟩
      rw [final,←raw_short ok.short ok.prices _ lo hi]
      exact short_strictly j lo below
  · obtain ⟨j,k,rfl⟩ := Law.decompose a
    obtain ⟨⟨_,room⟩,⟨f,low,paid⟩,bill⟩ := pt
    have eq := count_unique _ _ _ _ paid (deep_cost ok.long _)
    rw [deep_fee] at eq
    rw [deep_radius] at room
    rw [deep_at] at bill
    have final := deep_value ok.long _ _ bill
    have enabled : deepAllowed B R j := ⟨by omega,by omega⟩
    have le : k ≤ deepLast B R j := by unfold deepLast; omega
    rcases Nat.eq_or_lt_of_le le with hit|below
    · rw [hit] at final ⊢
      have key := raw_deep (B:=B) (R:=R) j lo hi
      exact Or.inl (Or.inr (Or.inr ⟨j,enabled,rfl,rfl,final.trans key⟩))
    · refine Or.inr ⟨_,menu_iff.mpr (Or.inr (Or.inr ⟨j,enabled,rfl⟩)),Or.inl ?_⟩
      rw [final,←raw_deep _ lo hi]
      exact deep_strictly j lo below

theorem Facts.real {d h B R r v} (ok : Facts d h) (lo : 5 ≤ r) (hi : r ≤ 10)
    (mem : v ∈ menu d B R r) : ∃ s p, Point B R r s p v := by
  obtain ⟨s,p,hit⟩ := menu_names mem
  exact ⟨_,_,ok.good.named ok.short ok.prices ok.long lo hi hit⟩

theorem Facts.dominate {d h B R r v s p} (ok : Facts d h)
    (lo : 5 ≤ r) (hi : r ≤ 10) (pt : Point B R r s p v) :
    ∃ u ∈ menu d B R r, v ≤ u := by
  rcases ok.cover lo hi pt with seen|⟨u,mem,better⟩
  · exact ⟨v,ok.good.mem seen,Nat.le_refl _⟩
  · exact ⟨u,mem,by omega⟩

theorem Facts.values {d h B R r v} (ok : Facts d h) (lo : 5 ≤ r) (hi : r ≤ 10) :
    Optimum B R r v ↔ Best (menu d B R r) v := by
  constructor
  · rintro ⟨⟨s,p,pt⟩,best⟩
    have upper (u : Nat) (mem : u ∈ menu d B R r) : u ≤ v := by
      obtain ⟨t,q,hit⟩ := ok.real lo hi mem
      exact best _ _ _ hit
    obtain ⟨u,mem,ge⟩ := ok.dominate lo hi pt
    have eq := Nat.le_antisymm (upper _ mem) ge
    exact ⟨eq ▸ mem,upper⟩
  · rintro ⟨hit,top⟩
    refine ⟨ok.real lo hi hit,?_⟩
    intro s p u pt
    obtain ⟨z,mem,ge⟩ := ok.dominate lo hi pt
    exact Nat.le_trans ge (top _ mem)

theorem Facts.winners {d h B R r v} (ok : Facts d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (best : Optimum B R r v) (s : Shape) (p : Site) :
    Point B R r s p v ↔ Named d B R r s p v := by
  constructor
  · intro pt
    rcases ok.cover (by omega) hi pt with done|⟨u,mem,better⟩
    · exact done
    · have top := ((ok.values (by omega) hi).mp best).2 _ mem
      omega
  · exact ok.good.named ok.short ok.prices ok.long (by omega) hi

end Langton.Exclusion.Radius.Joint.Corner
