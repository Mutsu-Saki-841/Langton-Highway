import CornerRule

/-! Two bounds used in the sharp rectangle argument. The medium
    budget caps are checked only on the proposed cards. The exhaustive
    implication therefore also bounds the unlisted placements. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

def lowCap (r : Nat) :=
  if r = 6 then 21826 else if r = 7 then 42522 else if r = 8 then 69122 else
  if r = 9 then 91844 else 109665

def Rival (s : Shape) (p : Site) :=
  s = decoded 0xB2F3 ∧ p = (-92,-75)

theorem Card.caps {w : Card} (test : w.limit) {r} (lo : 6 ≤ r) (hi : r ≤ 10) :
    (w.fee ≤ 5348 → w.price r ≤ lowCap r) ∧ w.price r ≤ peak r ∧
    (w.price r = peak r → w.code = 0xB2F3 ∧ w.pos = (-92,-75) ∧
      w.mobile = false ∧ w.fee = 8605) := by
  have h := of_decide_eq_true test
  obtain ⟨low,limit,a,b,c,z,y,endcase⟩ := h
  rcases (show r=6 ∨ r=7 ∨ r=8 ∨ r=9 ∨ r=10 by omega) with
    rfl|rfl|rfl|rfl|rfl
  all_goals
    refine ⟨?_,?_,fun eq => endcase ?_⟩ <;> simp [Card.price,lowCap,peak,limits] at * <;> omega

def Capped (B r v : Nat) (s : Shape) (p : Site) :=
  (B ≤ 5348 → v ≤ lowCap r) ∧ v ≤ peak r ∧
    (v = peak r → 8605 ≤ B ∧ Rival s p)

theorem Evidence.capped {d h} (ok : Evidence d h) {B R r s p v}
    (lo : 6 ≤ r) (hi : r ≤ 10) (part : Covered d s p) (pt : Point B R r s p v) :
    Capped B r v s p := by
  obtain ⟨_,⟨f,budget,fee⟩,bill⟩ := pt
  rcases part with lower|⟨w,mem,owns⟩
  · obtain ⟨w,mem,price,room,lt⟩ := lower r (by omega) hi f v fee bill
    obtain ⟨low,high,_⟩ := Card.caps (List.all_eq_true.mp ok.low w mem) lo hi
    exact ⟨by omega,by omega,fun _ => by omega⟩
  · obtain ⟨low,high,hit⟩ := Card.caps (List.all_eq_true.mp ok.low w mem) lo hi
    have rule := (ok.good.card mem owns).2.2
    have fixed : f = w.fee := count_unique _ _ _ _ fee (rule 5 (by decide) (by decide))
    have value := count_unique _ _ _ _ bill (rule r (by omega) hi)
    rw [value]
    refine ⟨fun _ => low (by omega),high,?_⟩
    intro equal
    obtain ⟨code,pos,flat,spent⟩ := hit equal
    obtain ⟨rfl,k,licensed,rfl⟩ := owns
    have zero := licensed.resolve_left (by simp [flat])
    exact ⟨by omega,by rw [code],by simp [Card.atStep,zero,pos,later]⟩

theorem small_bound : ∀ i : Fin 5, let r := i.val+6
    lowCap r < basis 4 r + 3538*rate r := by decide +kernel

theorem equality_test : ∀ i : Fin 5, let r := i.val+6
    peak r = basis 6 r + 4372*rate r → r = 6 := by decide +kernel

theorem strict_low (data : Prices) {r} (lo : 6 ≤ r) (hi : r ≤ 10) :
    lowCap r < shortValue 4 3538 r := by
  rw [priced_all data _ _ lo hi]
  have a := small_bound ⟨r-6,by omega⟩
  dsimp only at a
  rwa [Nat.sub_add_cancel lo] at a

theorem only_six (data : Prices) {r} (lo : 6 ≤ r) (hi : r ≤ 10)
    (hit : peak r = shortValue 6 4372 r) : r = 6 := by
  rw [priced_all data _ _ lo hi] at hit
  have a := equality_test ⟨r-6,by omega⟩
  dsimp only at a
  rw [Nat.sub_add_cancel lo] at a
  exact a hit

end Langton.Exclusion.Radius.Joint.Corner
