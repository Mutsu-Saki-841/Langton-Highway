import MainCost
import ExCostFibres

/-! Closed high-price inverse theorem. The candidate code covers the
    square when box is true and the union of all three domains otherwise. -/

namespace Langton.Exclusion.Cost

open Fibre

theorem exact_fibre (box : Bool) (f : Nat) (large : 8012 ≤ f) :
    (allStates box f).Nodup ∧ (allStates box f).length = Fibre.size box f ∧
    (∀ s, s ∈ allStates box f ↔ s.head = origin ∧ Scope box s ∧ Five s f) :=
  exact_list census hot_ok schedule_ok box f large

theorem decode_pair {f : Nat} (large : 8012 ≤ f) (box : Bool) (s : State) (e g : Nat) :
    (s.head = origin ∧ Scope box s ∧ Values s e f g) ↔
    ∃ i ∈ keys box f, stateAt f i = s ∧ Fibre.onset f i = e ∧ score10 f i = g :=
  observations census hot_ok schedule_ok large box s e g

theorem pair_unique {s t : State} {f e g e' g'} (large : 8012 ≤ f)
    (head : s.head = origin) (dom : Domain s) (v : Values s e f g)
    (head' : t.head = origin) (dom' : Domain t) (v' : Values t e' f g')
    (same : e = e' ∨ g = g') : s = t :=
  Fibre.recover census hot_ok schedule_ok large head dom v head' dom' v' same

theorem inverse_unique {s t : State} {f : Nat} (large : 8012 ≤ f)
    (head : s.head = origin) (dom : Domain s) (five : Five s f)
    (head' : t.head = origin) (dom' : Domain t) (five' : Five t f)
    (same : (∃ e, First s e ∧ First t e) ∨ (∃ g, Ten s g ∧ Ten t g)) : s = t :=
  observations_unique census hot_ok schedule_ok large head dom five head' dom' five' same

end Langton.Exclusion.Cost
