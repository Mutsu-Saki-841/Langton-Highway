import JointEndpoints

/-! Lower equality, including a converse. Each translated seed is
    compared with the selected residue, and equality keeps the
    original shape and anchor. No upper table of fitted coefficients
    is used in the comparisons. -/

namespace Langton.Exclusion.Radius.Joint
open Curves Motif

def lag (j : Nat) := (Law.intercept j 5 + 51)/63

theorem lag_table (j : Fin 10) :
    Law.time j.val + 158072 ≤ 6912*lag j.val ∧
    (Law.time j.val + 158072 = 6912*lag j.val → j.val = 4 ∧ lag j.val = 41) := by
  revert j
  decide +kernel

theorem long_room {a K : Nat} (cost : Law.price a 5 ≤ 63*K+11) (large : 41 ≤ K) :
    Law.time a ≤ H K ∧ (Law.time a = H K → a = lowerWord (K-41)) := by
  rw [Law.price_narrow _ (by decide) (by decide),Law.value,show Law.gain 5=63 by decide] at cost
  have h := lag_table ⟨a%10,by omega⟩
  dsimp only at h
  have eq : Law.time (a%10) + a/10*6912 = Law.time a := by
    rw [←Law.time_step,show a%10+a/10*10=a by omega]
  have room : lag (a%10) + a/10 ≤ K := by unfold lag; omega
  unfold H lowerWord
  omega

theorem long_choice (ok : Law.LongChecked) {B R r K v : Nat} (large : 432 ≤ K)
    (budget : B=63*K+11) (a : Nat) (pt : Point B R r champion (Deep.boxAnchor a) v) :
    v ≤ H K ∧ (v=H K → DeepHit K champion (Deep.boxAnchor a)) := by
  obtain ⟨_,⟨f,low,paid⟩,actual⟩ := pt
  rw [deep_at] at paid actual
  rw [deep_value ok _ _ paid,budget] at low
  obtain ⟨le,key⟩ := long_room low (by omega)
  have bound : v ≤ Law.time a := by
    rw [actual.eq (Deep.exact_all _).1]
    exact length_le ..
  exact ⟨Nat.le_trans bound le,fun hit => ⟨rfl,congrArg _ (key (by omega))⟩⟩

theorem short_table (j : Fin 17) :
    j = 6 ∨ ((Short.row j).e < 49799 ∧ (Short.row j).e < 43393+104+shortLength j) := by
  revert j
  decide +kernel

theorem short_selection (ok : ShortProfiles) (j : Fin 17) {k r v R : Nat}
    (inside : 141+2*k ≤ R) (late : 104 ≤ r) (paid : Count r (Short.seed j k) v) :
    v ≤ U (m R) r ∧ (v = U (m R) r → j = 6 ∧ k = m R) := by
  have le : k ≤ m R := by unfold m; omega
  rcases short_table j with rfl|h
  · have eq := quick_value ok late paid
    unfold U at eq ⊢
    omega
  · have size := (profile ok j k).long late
    rw [←paid.eq (Short.exact_all _ _).1,Short.E] at size
    have strict : v < U (m R) r := by unfold U; omega
    exact ⟨Nat.le_of_lt strict,fun e => False.elim (Nat.ne_of_lt strict e)⟩

theorem short_choice (ok : ShortProfiles) {K R r u} (j : Fin 17) (k : Nat)
    (room : radius (later (shortCase j).2 k) ≤ R)
    (late : 104 ≤ r) (afford : U (m R) r ≤ H K)
    (actual : Count r (Short.seed j (offset j+k)) u) :
    u ≤ H K ∧ (u=H K →
      ShortHit R (shortCase j).1 (later (shortCase j).2 k) ∧ U (m R) r = H K) := by
  obtain ⟨a,b,c,_⟩ := short_anchor j
  rw [anchor_step a b] at room
  obtain ⟨cap,hit⟩ := short_selection ok j (R:=R) (by omega) late actual
  refine ⟨Nat.le_trans cap afford,?_⟩
  intro eq
  obtain ⟨rfl,same⟩ := hit (by omega)
  refine ⟨⟨rfl,?_⟩,by omega⟩
  rw [(Plus.short_coordinates 6 k).2,same]
  rfl

theorem Detailed.compare (ok : Detailed) {B R r K u s p} (large : 432 ≤ K)
    (budget : B = 63*K+11) (room : 20*K+4 ≤ R) (late : 1040*K+182 ≤ r)
    (ordinary : Y (n R) r ≤ H K) (fast : U (m R) r ≤ H K) (pt : Point B R r s p u) :
    u ≤ H K ∧ (u = H K → Catalogue K R r s p) := by
  have mem := pt.1
  have actual := pt.2.2
  rcases Thin.cases ok.basics.scope.area.base ok.layer mem.1 p with
      cheap|⟨rfl,k,rfl⟩|⟨j,k,rfl,rfl,same⟩|⟨a,rfl,rfl⟩
  · have easy := cheap r (by omega) u actual
    have high := Y_base (R:=R) (by omega) r
    have width := mem.2
    unfold cap at easy
    have lt : u < H K := by omega
    exact ⟨Nat.le_of_lt lt,fun eq => False.elim (Nat.ne_of_lt lt eq)⟩
  · have width := mem.2
    rw [anchor_step (by decide) (by decide),
      show radius (-140,-123)=140 by decide] at width
    have pos : k ≤ n R := by unfold n; omega
    have curve : u = Y k r := six ok.waves k (by omega) actual
    have le := Y_mono pos r
    refine ⟨by omega,?_⟩
    intro eq
    have same := Y_unique (by omega) pos (curve.symm.trans eq) ordinary
    exact Or.inr (Or.inl ⟨⟨rfl,congrArg _ same⟩,by omega⟩)
  · rw [same] at actual
    have sel := short_choice ok.basics.profiles j k mem.2 (by omega) fast actual
    exact ⟨sel.1,fun eq => Or.inr (Or.inr (sel.2 eq))⟩
  · have sel := long_choice ok.basics.scope.area.base.long large budget a pt
    exact ⟨sel.1,fun eq => Or.inl (sel.2 eq)⟩

end Langton.Exclusion.Radius.Joint
