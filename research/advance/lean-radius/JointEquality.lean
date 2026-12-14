import JointChoice

/-! Necessary and sufficient lower-equality test and complete list of
    maximizing placements on it. The first equality is coordinatewise
    minimal. Both possible kinds of additional tie do occur. -/

namespace Langton.Exclusion.Radius.Joint
open Curves

theorem Detailed.on_grid (ok : Detailed) {B R r K} (large : 432 ≤ K)
    (budget : B=63*K+11) (room : 20*K+4 ≤ R) (late : 1040*K+182 ≤ r)
    (ordinary : Y (n R) r ≤ H K) (fast : U (m R) r ≤ H K) :
    Optimum B R r (H K) ∧ centre B R r = 1260*H K+lowerError ∧
      (∀ s p, Point B R r s p (H K) ↔ Catalogue K R r s p) := by
  have grid : Grid B R r (H K) K := by unfold Grid H; omega
  have best {s p u} (pt : Point B R r s p u) := ok.compare large budget room late ordinary fast pt
  have key := deep_hit ok.basics.scope.area.base.long grid
  have win : Optimum B R r (H K) := ⟨⟨_,_,key⟩,fun _ _ _ h => (best h).1⟩
  have lo : 5 ≤ r := by omega
  have guard := ok.basics.lower lo win
  have lead := long_le B R r
  rw [grid.long_value] at lead
  refine ⟨win,by omega,?_⟩
  intro s p
  constructor
  · exact fun h => (best h).2 rfl
  · rintro (⟨rfl,rfl⟩|⟨⟨rfl,rfl⟩,six⟩|⟨⟨rfl,rfl⟩,short⟩)
    · exact key
    · rw [←six]
      exact ok.six_hit (by omega) (by unfold n; omega) (by omega)
    · have paid := (ok.necessary grid win).2.2.2
      rw [←short]
      exact ok.quick_hit paid (by unfold m; omega) (by omega)

theorem Detailed.equality (ok : Detailed) {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    centre B R r = 1260*v + lowerError ↔ Bottom B R r := by
  constructor
  · intro eq
    rcases ok.basics.lower_cases lo win with low|⟨_,K,grid⟩
    · omega
    obtain ⟨large,ord,fast,_⟩ := ok.necessary grid win
    exact ⟨K,large,grid.2.1,grid.2.2.1,grid.2.2.2.1,
      by rwa [grid.value],by rwa [grid.value]⟩
  · rintro ⟨K,large,budget,room,late,ord,fast⟩
    have result := ok.on_grid large budget room late ord fast
    rw [win.unique result.1]
    exact result.2.1

theorem Detailed.first (ok : Detailed) {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v)
    (eq : centre B R r = 1260*v+lowerError) :
    27227 ≤ B ∧ 8644 ≤ R ∧ 449462 ≤ r := by
  obtain ⟨K,large,budget,room,late,_⟩ := (ok.equality lo win).mp eq
  omega

theorem first_radius {K r} (large : 432 ≤ K) (late : 1040*K+182 ≤ r) :
    Y (n (20*K+4)) r < H K ∧ U (m (20*K+4)) r < H K := by
  have g : Grid (63*K+11) (20*K+4) r (H K) K := by unfold Grid H; omega
  rw [g.minimum.1,g.start]
  unfold U m H; omega

theorem Detailed.minimum (ok : Detailed) {K r} (large : 432 ≤ K) (late : 1040*K+182 ≤ r) :
    Optimum (63*K+11) (20*K+4) r (H K) ∧
      centre (63*K+11) (20*K+4) r = 1260*H K+lowerError ∧
      (∀ s p, Point (63*K+11) (20*K+4) r s p (H K) ↔ DeepHit K s p) := by
  obtain ⟨a,b⟩ := first_radius large late
  obtain ⟨win,eq,list⟩ := ok.on_grid large rfl (Nat.le_refl _) late
    (Nat.le_of_lt a) (Nat.le_of_lt b)
  refine ⟨win,eq,?_⟩
  intro s p
  rw [list,Catalogue]
  simp only [Nat.ne_of_lt a,Nat.ne_of_lt b,and_false,or_false]

theorem Detailed.sharp (ok : Detailed) :
    Optimum 27227 8644 449462 2827912 ∧
    centre 27227 8644 449462 = 1260*2827912+lowerError ∧
    (∀ s p, Point 27227 8644 449462 s p 2827912 ↔
        s = decoded 0x4238 ∧ p = (-7974,-7945)) :=
  ok.minimum (K:=432) (r:=449462) (by decide) (by decide)

theorem Detailed.first_tie (ok : Detailed) :
    Optimum 27857 8868 460012 2897032 ∧
    centre 27857 8868 460012 = 1260*2897032+lowerError ∧
    (∀ s p, Point 27857 8868 460012 s p 2897032 ↔ DeepHit 442 s p ∨ SixHit 8868 s p) := by
  have detail := ok.on_grid (K:=442) (B:=27857) (R:=8868) (r:=460012)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
  refine ⟨detail.1,detail.2.1,?_⟩
  intro s p
  change Point _ _ _ _ _ (H 442) ↔ _
  rw [detail.2.2,Catalogue]
  simp only [show Y (n 8868) 460012 = H 442 by decide,
    show U (m 8868) 460012 ≠ H 442 by decide,and_false,and_true,or_false]

theorem Detailed.second_tie (ok : Detailed) :
    Optimum 28991 43235 478603 3021448 ∧
    centre 28991 43235 478603 = 1260*3021448+lowerError ∧
    (∀ s p, Point 28991 43235 478603 s p 3021448 ↔ DeepHit 460 s p ∨ ShortHit 43235 s p) := by
  have detail := ok.on_grid (K:=460) (B:=28991) (R:=43235) (r:=478603)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
  refine ⟨detail.1,detail.2.1,?_⟩
  intro s p
  change Point _ _ _ _ _ (H 460) ↔ _
  rw [detail.2.2,Catalogue]
  simp only [show Y (n 43235) 478603 ≠ H 460 by decide,
    show U (m 43235) 478603 = H 460 by decide,and_false,and_true,false_or]

end Langton.Exclusion.Radius.Joint
