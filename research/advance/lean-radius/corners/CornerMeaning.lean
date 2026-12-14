import CornerSwitch

/-! Semantics of the original endpoint rule. At most 28 anchors
    determine the value. The list for the full inverse image allows
    earlier tied members of the 597F ray as well. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform Curves

def LastAnchor (B R : Nat) (s : Shape) (p : Site) :=
  (∃ j, shortAllowed B R j ∧ s = shortShape j ∧ p = shortAt j (shortLast B R j)) ∨
  (∃ j, deepAllowed B R j ∧ s = champion ∧
     p = Deep.boxAnchor (j.val+deepLast B R j*10)) ∨
  (3823 ≤ B ∧ 140 ≤ R ∧ SixHit R s p)

def AllowedAnchor (B R r : Nat) (s : Shape) (p : Site) :=
  LastAnchor B R s p ∨ (3823 ≤ B ∧ 140 ≤ R ∧ s = decoded 0x597F ∧
    ∃ k < n R, p = later (-140,-123) k ∧ r ≤ 104*k+1888)

def Captures (B R r : Nat) :=
  ∃ v, Optimum B R r v ∧ ∃ s p, LastAnchor B R s p ∧ Point B R r s p v

def Recovers (B R r : Nat) :=
  Captures B R r ∧
  ∀ v, Optimum B R r v → ∀ s p, Point B R r s p v → AllowedAnchor B R r s p

def Uniform (rule : Nat → Nat → Nat → Prop) (w b a : Nat) :=
  ∀ B R r, b ≤ B → a ≤ R → w ≤ r → rule B R r

theorem Complete.captures {d h} (cert : Complete d h) {B R r}
    (zone : Accurate B R r) : Captures B R r := by
  have pa : 3823 ≤ B ∧ 1664 ≤ R ∧ 5 ≤ r := by
    unfold Accurate ValueRegion Region Beyond at zone; omega
  have anyScore : endShort B R r 0 ∈ scores B R r := score_iff.mpr (Or.inl ⟨0,rfl⟩)
  obtain ⟨v,top⟩ := attained anyScore
  refine ⟨_,(cert.accurate zone).mpr top,?_⟩
  rcases score_iff.mp top.1 with ⟨j,eq⟩|⟨j,cost,eq⟩|⟨late,eq⟩
  · have enabled : shortAllowed B R j := by
      have := (short_data j).2.2.2.2.2.1
      have := (short_data j).2.2.1
      unfold shortAllowed; omega
    exact ⟨_,_,Or.inl ⟨j,enabled,rfl,rfl⟩,
      cert.suite.realized pa.1 pa.2.1 pa.2.2 (Or.inl ⟨j,rfl,rfl,eq⟩)⟩
  · have enabled : deepAllowed B R j := ⟨cost,by omega⟩
    exact ⟨_,_,Or.inr (Or.inl ⟨j,enabled,rfl,rfl⟩),
      cert.suite.realized pa.1 pa.2.1 pa.2.2 (Or.inr (Or.inl ⟨j,cost,rfl,rfl,eq⟩))⟩
  · rw [eq]
    exact ⟨_,_,Or.inr (Or.inr ⟨pa.1,by omega,rfl,rfl⟩),
      cert.suite.sixth pa.1 (by unfold n; omega) late⟩

theorem admits_anchor {B R r s p v} (paid : 3823 ≤ B) (large : 1664 ≤ R)
    (hit : Platform.Listed B R r s p v) : AllowedAnchor B R r s p := by
  rcases hit with ⟨j,rfl,rfl,_⟩ | ⟨j,cheap,rfl,rfl,_⟩ | ⟨_,_,rfl,k,le,rfl,same⟩
  · have := (short_data j).2.2.2.2.2.1
    have := (short_data j).2.2.1
    exact Or.inl (Or.inl ⟨j,⟨by omega,by omega⟩,rfl,rfl⟩)
  · exact Or.inl (Or.inr (Or.inl ⟨j,⟨cheap,by omega⟩,rfl,rfl⟩))
  · rcases Nat.eq_or_lt_of_le le with eq|lt
    · subst k; exact Or.inl (Or.inr (Or.inr ⟨paid,by omega,rfl,rfl⟩))
    · exact Or.inr ⟨paid,by omega,rfl,k,lt,rfl,by omega⟩

theorem Complete.recovers {d h} (cert : Complete d h) {B R r}
    (zone : Recovered B R r) (outside : B < 8605 ∨ 8717 ≤ B ∨ R < 8885 ∨
      8887 ≤ R ∨ r ≠ 6) :
    Recovers B R r := by
  have pa : 3823 ≤ B ∧ 1664 ≤ R ∧ 5 ≤ r := by
    unfold Recovered Region Beyond at zone; omega
  refine ⟨cert.captures (zone.imp Or.inl id),?_⟩
  intro v best s p pt
  rcases (cert.recovered zone best s p).mp pt with yes|more
  · exact admits_anchor pa.1 pa.2.1 yes
  · unfold Extra at more; omega

theorem disjoint : ∀ j : Fin 17,
    shortShape j ≠ decoded 0x597F ∧ shortShape j ≠ decoded 0xB2F3 ∧
    shortShape j ≠ decoded 0x0CA3 := by decide +kernel

theorem omitted {B R r} {s : Shape}
    (which : s = decoded 0xB2F3 ∨ s = decoded 0x0CA3) (p : Site) :
    ¬AllowedAnchor B R r s p := by
  have not_short (j : Fin 17) : s ≠ shortShape j := by
    rcases which with rfl|rfl
    · exact Ne.symm (disjoint j).2.1
    · exact Ne.symm (disjoint j).2.2
  have long : s ≠ champion := by rcases which with rfl|rfl <;> decide
  have six : s ≠ decoded 0x597F := by rcases which with rfl|rfl <;> decide
  rintro ((⟨j,_,eq,_⟩|⟨_,_,eq,_⟩|⟨_,_,eq,_⟩)|⟨_,_,eq,_⟩)
  · exact not_short j eq
  · exact long eq
  · exact six eq
  · exact six eq

end Langton.Exclusion.Radius.Joint.Corner
