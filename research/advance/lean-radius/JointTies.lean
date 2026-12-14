import JointIntervals

/-! A lower tie is possible only at the last two admissible radii.
    The six-term endpoint can tie on exactly two of its linear pieces. -/

namespace Langton.Exclusion.Radius.Joint.Interval

def six (K R r : Nat) := Y (n R) r = H K
def quick (K R r : Nat) := U (m R) r = H K

theorem room_steps {K R : Nat} (large : 432 ≤ K) (room : lower K ≤ R) :
    n (R+2) = n R + 1 ∧ m (R+2) = m R + 1 := by
  unfold n m; unfold lower at room; omega

theorem six_case {K R r : Nat} (large : 432 ≤ K) (tie : six K R r) :
    H K < 149078+6*r ∧ U (m R) r < H K := by
  unfold six at tie
  have wide : H K < 149078+6*r := by
    apply Nat.lt_of_not_ge
    intro brief
    exact Nat.ne_of_lt (short_branch (R:=R) large brief).1 tie
  exact ⟨wide,(ordinary_branch (R:=R) large wide).2 (Nat.le_of_eq tie)⟩

theorem quick_case {K R r : Nat} (large : 432 ≤ K) (mem : R ≤ last K r)
    (tie : quick K R r) :
    149078+6*r < H K ∧ Y (n R) r < H K ∧ 43393+116*m R+r = H K := by
  have bill := ((test large).mpr mem).1
  have brief : 149078+6*r ≤ H K := by
    apply Nat.le_of_not_gt
    intro wide
    exact Nat.ne_of_lt ((ordinary_branch large wide).2 bill) tie
  refine ⟨?_,(short_branch large brief).1,?_⟩
  · unfold H at *; omega
  · unfold quick U at tie
    omega

theorem step_y (k r : Nat) (wide : 104*k+1888 < r) :
    Y k r < Y (k+1) r := by
  unfold Y
  apply Nat.add_lt_add_of_lt_of_le
  apply Nat.add_lt_add_of_lt_of_le
  apply Nat.add_lt_add_of_lt_of_le
  apply Nat.add_lt_add_of_lt_of_le
  apply Nat.add_lt_add_of_lt_of_le
  all_goals omega

theorem last_two {K R r : Nat} (large : 432 ≤ K) (room : lower K ≤ R)
    (mem : R ≤ last K r) (tie : six K R r ∨ quick K R r) :
    R = last K r ∨ R+1 = last K r := by
  obtain ⟨hn,hm⟩ := room_steps large room
  have cut : last K r < R+2 := by
    apply Nat.lt_of_not_ge
    intro inside
    obtain ⟨y,u⟩ := (test large).mpr inside
    rw [hn] at y; rw [hm] at u
    rcases tie with a | a
    · have early := (six_case large a).1
      unfold six at a
      have h : 104*n R+1888 < r := by unfold Y at a; omega
      have := step_y _ _ h
      omega
    · unfold quick U at a; unfold U at u; omega
  omega

def pieceOne (K k r : Nat) :=
  104*k+1888 < r ∧ r < 104*k+3079 ∧ 150966+104*k+5*r = H K

def pieceFive (K k r : Nat) :=
  104*k+4952 < r ∧ r < 104*k+6416 ∧ 167740+520*k+r = H K

theorem two_pieces {K k r : Nat} (large : 432 ≤ K) :
    Y k r = H K ↔ pieceOne K k r ∨ pieceFive K k r := by
  unfold Y pieceOne pieceFive H
  by_cases a : r ≤ 104*k+1888
  · omega
  by_cases b : r < 104*k+3079
  · omega
  by_cases c : r ≤ 104*k+3793
  · omega
  by_cases d : r ≤ 104*k+4950
  · omega
  by_cases e : r ≤ 104*k+4952
  · rcases (show r=104*k+4951 ∨ r=104*k+4952 by omega) with h|h <;> omega
  by_cases f : r < 104*k+6416 <;> omega

theorem six_lower {K R r : Nat} (large : 432 ≤ K) (room : lower K ≤ R)
    (late : firstWidth K ≤ r) (tie : six K R r) :
    442 ≤ K ∧ 8868 ≤ R ∧ 460012 ≤ r := by
  unfold lower at room
  unfold firstWidth at late
  rcases (two_pieces large).mp tie with x|x
  · unfold pieceOne n H at x; omega
  · unfold pieceFive n H at x
    rcases (show K=439 ∨ K=440 ∨ K=441 ∨ K=442 ∨ K≥443 by omega) with h|h|h|h|h <;> omega

theorem quick_lower {K R r : Nat} (large : 432 ≤ K) (mem : R ≤ last K r)
    (late : firstWidth K ≤ r) (tie : quick K R r) :
    460 ≤ K ∧ 43233 ≤ R ∧ 478603 ≤ r := by
  unfold firstWidth at late
  obtain ⟨short,_,eq⟩ := quick_case large mem tie
  unfold H at short eq; unfold m at eq
  rcases (show K=459 ∨ K=460 ∨ K≥461 by omega) with h|h|h <;> omega

end Langton.Exclusion.Radius.Joint.Interval
