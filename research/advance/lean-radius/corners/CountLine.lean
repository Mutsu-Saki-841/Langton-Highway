import CountRange

/-! The complete optimizer set on each peak rectangle is a finite
    segment of a single ray of translates, with no gaps. -/

namespace Langton.Exclusion.Radius.Joint.Corner.Ties

theorem enlarge {B R r s p v b a} (pt : Point b a r s p v)
    (cheap : b ≤ B) (room : a ≤ R) : Point B R r s p v := by
  obtain ⟨⟨shape,inside⟩,⟨f,low,fee⟩,price⟩ := pt
  exact ⟨⟨shape,by omega⟩,⟨f,by omega,fee⟩,price⟩

theorem Limits.upper {d h r B R v b a} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (opt : Optimum B R r v) (cheap : b ≤ B) (room : a ≤ R) :
    ∀ u ∈ menu d b a r, u ≤ v := by
  intro u mem
  obtain ⟨s,p,pt⟩ := ok.real (by omega) hi mem
  exact opt.2 _ _ _ (enlarge pt cheap room)

theorem Limits.tight {d h r B R} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (opt : Optimum B R r (peak r).score) :
    ((peak r).B₁ ≤ B → R ≤ (peak r).R₂) ∧
    ((peak r).R₁ ≤ R → B ≤ (peak r).B₂) := by
  obtain ⟨_,⟨v,mem,high⟩,⟨u,seen,large⟩⟩ := ok.edge lo hi
  constructor
  · intro cheap
    exact Nat.le_of_not_gt fun big =>
      Nat.not_lt.mpr (ok.upper lo hi opt cheap big _ mem) high
  · intro room
    exact Nat.le_of_not_gt fun rich =>
      Nat.not_lt.mpr (ok.upper lo hi opt rich room _ seen) large

theorem Limits.place {d h r B R} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (cheap : (peak r).B₁ ≤ B) {j} (fit : radius (line r j).2 ≤ R) :
    Point B R r (line r j).1 (line r j).2 (peak r).score := by
  let k := min j (peak r).run
  obtain ⟨w,mem,code,pos,fee,price,mobile⟩ := ok.locate lo hi k (by unfold k; omega)
  have loc : w.Belongs (line r j).1 (line r j).2 := by
    refine ⟨by simp [line,code],j-k,?_,?_⟩
    · by_cases eq : k = (peak r).run
      · exact Or.inl (mobile eq)
      · right; unfold k at eq ⊢; omega
    · rw [Card.atStep,pos]
      have le : k ≤ j := by unfold k; omega
      apply Prod.ext <;> simp only [later,line] <;> omega
  rw [←price]
  exact ok.good.physical mem loc (by omega) fit (by omega) hi

theorem Limits.line_member {d h r B R} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (cheap : (peak r).B₁ ≤ B) (opt : Optimum B R r (peak r).score) {s p}
    (pt : Point B R r s p (peak r).score) :
    ∃ j, (s,p) = line r j ∧ j < (peak r).count ∧
      ((peak r).R₁ > R → j < (peak r).count-1) := by
  have room := (ok.tight lo hi opt).1 cheap
  rcases (ok.winners lo hi opt _ _).mp pt with
      ⟨w,mem,_,inside,⟨rfl,k,_,rfl⟩,eq⟩|⟨j,fit,_,_,eq⟩|⟨j,fit,_,_,eq⟩
  · obtain ⟨_,code,j,pos⟩ := ok.origin lo hi mem eq.symm
    have e : w.atStep k = (line r (j+k)).2 := by
      rw [Card.atStep,pos]
      apply Prod.ext <;> simp only [later,line] <;> omega
    rw [e] at inside
    exact ⟨_,by rw [e,code]; rfl,line_end lo hi room inside⟩
  · exact (excludes_short lo hi room _ fit eq).elim
  · exact (excludes_deep lo hi room _ fit eq).elim

theorem Limits.hits {d h r B R} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (zone : inRange B R r) : Optimum B R r (peak r).score := by
  obtain ⟨b,c,t,u⟩ := zone
  refine ⟨⟨_,_,ok.place lo hi b
    (include_line lo hi t (j:=0) (by have := (dimensions lo hi).2.2.1; omega))⟩,?_⟩
  intro s p v pt
  obtain ⟨a,mem,high⟩ := ok.dominate (by omega) hi (enlarge pt c u)
  exact Nat.le_trans high ((ok.edge lo hi).1 _ mem)

theorem Limits.arrangement {d h r B R} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (zone : inRange B R r) (s : Shape) (p : Site) :
    Point B R r s p (peak r).score ↔ ∃ j < (peak r).count, (s,p) = line r j := by
  constructor
  · intro pt
    obtain ⟨j,eq,le,_⟩ := ok.line_member lo hi zone.1 (ok.hits lo hi zone) pt
    exact ⟨j,le,eq⟩
  · rintro ⟨j,le,eq⟩
    have both := Prod.mk.inj (show (s,p) = ((line r j).1,(line r j).2) from eq)
    rw [both.1,both.2]
    exact ok.place lo hi zone.1 (include_line lo hi zone.2.2.1 le)

end Langton.Exclusion.Radius.Joint.Corner.Ties
