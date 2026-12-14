import PlatformRows

/-! Common geometric alternatives and the large-window three-way bound. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Curves Motif

def Ordinary (s : Shape) (p : Site) :=
  Radius.Ordinary (boardAt s p) p ∧ (Early.Small (boardAt s p) p ∨ Early.Ray s p)

def ShortPlace (s : Shape) (p : Site) :=
  ∃ j k, s = shortShape j ∧ p = shortAt j k

def DeepPlace (s : Shape) (p : Site) :=
  ∃ a, s = champion ∧ p = Deep.boxAnchor a

theorem Checks.cases (ok : Checks) {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    Ordinary s p ∨ ShortPlace s p ∨ DeepPlace s p := by
  rcases Radius.first_hit (single_sound ok.base.blank) (coordinates shape) p with
    untouched | close | ⟨b,hb,k,rfl⟩
  · exact Or.inl ⟨untouched.implies p,Or.inl (Early.limited untouched)⟩
  · have direct := Radius.near_sound (List.all_eq_true.mp ok.base.near4 _ shape) p close
    exact Or.inl ⟨direct.implies p,Or.inl (Early.limited direct)⟩
  have base := List.all_eq_true.mp (List.all_eq_true.mp ok.base.far4 s shape) b hb
  have extra := List.all_eq_true.mp (List.all_eq_true.mp ok.early s shape) b hb
  rw [Bool.or_eq_true] at base extra
  by_cases special : Exclusion.special.contains (s,b)
  · rw [List.contains_iff_mem,special_iff] at special
    rcases special with ⟨j,eq⟩|eq
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq.symm
      have both := Plus.short_coordinates j k
      exact Or.inr (Or.inl ⟨j,offset j+k,both.1,both.2⟩)
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
      exact Or.inr (Or.inr ⟨3+k,rfl,deep_front k⟩)
  · exact Or.inl ⟨Radius.along_sound (base.resolve_left special) k,
      Early.along_sound (extra.resolve_left special) k⟩

theorem six_index {k R : Nat} (allowed : radius (later (-140,-123) k) ≤ R) : k ≤ n R := by
  rw [anchor_step (by decide) (by decide),
      show radius (-140,-123)=140 by decide] at allowed
  unfold n; omega

theorem short_index {j : Fin 17} {k R : Nat} (allowed : radius (shortAt j k) ≤ R) :
    141+2*k ≤ R := by
  rw [short_distance] at allowed
  have := (short_data j).2.1
  omega

theorem deep_choice (ok : Law.LongChecked) {B R r K u : Nat}
    (budget : Block K B) (a : Nat) (pt : Point B R r champion (Deep.boxAnchor a) u) :
    u ≤ H K ∧ (u = H K → DeepHit K champion (Deep.boxAnchor a)) := by
  obtain ⟨_,⟨f,low,paid⟩,actual⟩ := pt
  have eq := count_unique _ _ _ _ paid (deep_cost ok a)
  unfold Block at budget
  obtain ⟨bound,hit⟩ := long_room (K:=K) (a:=a) (by omega) (by omega)
  have hi : u ≤ Law.time a := by
    rw [deep_at] at actual
    rw [actual.eq (Deep.exact_all _).1]
    exact length_le ..
  exact ⟨by omega,fun h => ⟨rfl,congrArg _ (hit (by omega))⟩⟩

def Ranking (K R r : Nat) (s : Shape) (p : Site) (v : Nat) :=
  v < Y (n R) r ∨
  (∃ k ≤ n R, s=decoded 0x597F ∧ p=later (-140,-123) k ∧ v=Y k r) ∨
  (v ≤ U (m R) r ∧ (v=U (m R) r → ShortHit R s p)) ∨
  (v ≤ H K ∧ (v=H K → DeepHit K s p))

theorem Checks.comparison (ok : Checks) {B R r K s p u} (budget : Block K B)
    (room : firstRadius K ≤ R) (late : firstWidth K ≤ r) (pt : Point B R r s p u) :
    Ranking K R r s p u := by
  obtain ⟨big,wide⟩ := active budget room late
  have inside := pt.1.2
  rcases ok.cases pt.1.1 p with ⟨_,small|⟨rfl,k,rfl⟩⟩ | ⟨j,k,rfl,rfl⟩ | ⟨a,rfl,rfl⟩
  · have t := small R r inside (by omega) u pt.2.2
    exact Or.inl (Nat.lt_of_lt_of_le (t.lower (by omega)) (Y_base (by omega) _))
  · exact Or.inr (Or.inl ⟨k,six_index inside,rfl,rfl,six ok.curves k (by omega) pt.2.2⟩)
  · have bill := pt.2.2
    rw [short_board] at bill
    obtain ⟨le,eq⟩ := short_selection ok.profiles j (short_index inside) (by omega) bill
    refine Or.inr (Or.inr (Or.inl ⟨le,?_⟩))
    intro hit
    obtain ⟨rfl,rfl⟩ := eq hit
    exact ⟨rfl,rfl⟩
  · exact Or.inr (Or.inr (Or.inr (deep_choice ok.base.long budget a pt)))

theorem Ranking.upper {K R r s p v} (h : Ranking K R r s p v) :
    v ≤ max (H K) (max (Y (n R) r) (U (m R) r)) := by
  rcases h with low|⟨k,b,_,_,eq⟩|short|long
  · omega
  · have := Y_mono b r; omega
  · omega
  · omega

end Langton.Exclusion.Radius.Joint.Platform
