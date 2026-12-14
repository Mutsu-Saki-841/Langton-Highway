import CornerFreeze
import PlatformRows

/-! Full six-column validation of each card, including the unbounded
    parameter of a mobile card. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Fast

def Card.admits (w : Card) (k : Nat) := w.mobile = true ∨ k = 0

def Card.Belongs (w : Card) (s : Shape) (p : Site) :=
  s = decoded w.code ∧ ∃ k, w.admits k ∧ p = w.atStep k

def Backed (d : Array Card) := d.toList.all Card.valid = true

def Narrow (d : Array Card) := d.toList.all Card.limit = true

theorem actual {s : State} {z : Plus.Receipt} (stop : Cost.Stop s z.e)
    (paid : Plus.Billing s z.e z.f z.g z.i z.j z.l z.v) (late : 20 ≤ z.e)
    {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Count r s (z.price r) := by
  rw [←Plus.receipt stop paid late lo hi]
  exact count_at stop.read.standard _

theorem Card.start {w : Card} {s p} {z : Plus.Receipt}
    (found : Plus.tryBoard (translates s p) 1 blankBytes = some z)
    (agree : w.accepts z) {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Count r (boardAt s p) (w.price r) := by
  obtain ⟨_,stop,paid⟩ := Plus.tryBoard_sound (j:=1) virgin (by decide) (by decide) found
  simp only [accepts,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at agree
  obtain ⟨⟨⟨⟨⟨⟨time,a⟩,b⟩,c⟩,d⟩,e⟩,f⟩ := agree
  have bill := actual (z:=z) stop paid time lo hi
  simpa only [price,Plus.Receipt.price,a,b,c,d,e,f] using bill

theorem Card.translate {w : Card} {n p} (ok : w.walk n p)
    {k : Nat} (licensed : w.admits k) {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Count r (boardAt (decoded w.code) (later p k)) (w.price r) := by
  induction n generalizing p k with
  | zero => contradiction
  | succ n ih =>
    simp only [walk,Bool.and_eq_true,Bool.or_eq_true,Bool.not_eq_true',Option.any_eq_true] at ok
    obtain ⟨⟨z,found,agree⟩,more⟩ := ok
    have bill := Card.start found agree lo hi
    cases k with
    | zero => rwa [show later p 0 = p by simp [later]]
    | succ k =>
      rcases more with (static|strip)|next
      · unfold admits at licensed
        simp [static] at licensed
      · exact (fixed_board strip (k+1) lo hi).mpr bill
      · rw [←later_add]
        exact ih next (Or.inl (licensed.resolve_right (by omega)))

theorem Backed.card {d : Array Card} (ok : Backed d) {w : Card} (mem : w ∈ d.toList)
    {s p} (owns : w.Belongs s p) :
    s ∈ shapes4 ∧ radius w.pos ≤ radius p ∧
    ∀ r, 5 ≤ r → r ≤ 10 → Count r (boardAt s p) (w.price r) := by
  have h := List.all_eq_true.mp ok w mem
  simp only [Card.valid,Bool.and_eq_true,decide_eq_true_eq] at h
  obtain ⟨⟨shape,location⟩,test⟩ := h
  obtain ⟨rfl,k,fit,rfl⟩ := owns
  refine ⟨decoded_ok shape,?_,fun _ lo hi => Card.translate test fit lo hi⟩
  rw [Card.atStep]
  rcases location with ⟨x,y⟩|flat
  · rw [anchor_step x y]; omega
  · have zero := fit.resolve_left (by simp [flat])
    simp [zero,later]

theorem Card.root (w : Card) : w.Belongs (decoded w.code) w.pos :=
  ⟨rfl,0,Or.inr rfl,by simp [atStep,later]⟩

theorem Backed.physical {d : Array Card} (ok : Backed d) {w : Card} (mem : w ∈ d.toList)
    {B R r s p} (owns : w.Belongs s p) (cost : w.fee ≤ B) (room : radius p ≤ R)
    (lo : 5 ≤ r) (hi : r ≤ 10) :
    Point B R r s p (w.price r) := by
  obtain ⟨shape,_,all⟩ := ok.card mem owns
  exact ⟨⟨shape,room⟩,⟨_,cost,all 5 (by decide) (by decide)⟩,all r lo hi⟩

end Langton.Exclusion.Radius.Joint.Corner
