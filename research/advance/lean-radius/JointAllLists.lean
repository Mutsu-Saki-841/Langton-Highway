import JointQuickList

/-! Exact early counts and the least eventual constant-increment step. -/

namespace Langton.Exclusion.Radius.Joint.Interval

def ordinaryList (K : Nat) :=
  if K < 459 then (sample K).filter (fun r => decide (firstWidth K ≤ r)) else widths K

def ordinaryCount (K : Nat) :=
  if K < 442 then 0 else if K < 445 then 1 else if K < 456 then 2 else
  if K < 458 then 3 else if K = 458 then 4 else count K

def shortList (K : Nat) := if K < 460 then [] else quickWidths K
def shortCount (K : Nat) := if K < 460 then 0 else quickCount K
def listed (K : Nat) := ordinaryList K ++ shortList K
def totalCount (K : Nat) := ordinaryCount K + shortCount K

theorem exact_filter {K r : Nat} (large : 432 ≤ K) :
    ordinaryWidth K r ↔ r ∈ sample K ∧ firstWidth K ≤ r := by
  rw [sample,List.mem_append,lookup_one,lookup_five]
  constructor
  · rintro ⟨R,mem,hit⟩
    refine ⟨?_,mem.2.1⟩
    rcases (two_pieces large).mp hit with a|a
    · exact Or.inl ⟨_,a⟩
    · exact Or.inr ⟨_,a⟩
  · rintro ⟨which,late⟩
    have pieces : ∃ k, pieceOne K k r ∨ pieceFive K k r := by
      rcases which with ⟨k,a⟩|⟨k,a⟩
      · exact ⟨_,Or.inl a⟩
      · exact ⟨_,Or.inr a⟩
    obtain ⟨k,h⟩ := pieces
    have hit : six K (140+2*k) r := by
      unfold six
      rw [show n (140+2*k) = k by unfold n; omega]
      exact (two_pieces large).mpr h
    have enough := (six_case large hit).2
    refine ⟨_,⟨?_,late,(test large).mp ⟨Nat.le_of_eq hit,Nat.le_of_lt enough⟩⟩,hit⟩
    unfold lower
    rcases h with a|a
    · unfold pieceOne H at a; omega
    · unfold pieceFive H at a; omega

set_option maxHeartbeats 6000000 in
theorem early : ∀ i : Fin 27, let K := 432+i.val
    (ordinaryList K).Nodup ∧ (ordinaryList K).length = ordinaryCount K := by
  decide +kernel

theorem all_ordinary {K : Nat} (large : 432 ≤ K) :
    (ordinaryList K).Nodup ∧ (ordinaryList K).length = ordinaryCount K ∧
    ∀ r, r ∈ ordinaryList K ↔ ordinaryWidth K r := by
  by_cases old : K < 459
  · have a := early ⟨K-432,by omega⟩
    dsimp only at a
    rw [show 432+(K-432)=K by omega] at a
    refine ⟨a.1,a.2,?_⟩
    intro r
    rw [ordinaryList,if_pos old,List.mem_filter,decide_eq_true_eq,exact_filter large]
  · have same : ordinaryCount K = count K := by
      simp [ordinaryCount,show ¬K<442 by omega,show ¬K<445 by omega,show ¬K<456 by omega,
        show ¬K<458 by omega,show ¬K=458 by omega]
    rw [ordinaryList,if_neg old,same]
    exact widths_complete (by omega)

theorem all_short {K : Nat} (large : 432 ≤ K) :
    (shortList K).Nodup ∧ (shortList K).length = shortCount K ∧
    ∀ r, r ∈ shortList K ↔ shortWidth K r := by
  by_cases old : K < 460
  · rw [shortList,if_pos old,shortCount,if_pos old]
    refine ⟨by simp,rfl,?_⟩
    intro r
    have never : ¬ shortWidth K r := by
      rintro ⟨R,h⟩
      exact Nat.not_le_of_lt old ((quick_start large).mp ⟨R,r,h⟩)
    simp [never]
  · rw [shortList,if_neg old,shortCount,if_neg old]
    exact quick_complete (by omega)

theorem separated {K r s : Nat} (large : 432 ≤ K)
    (ordinary : ordinaryWidth K r) (short : shortWidth K s) : s < r := by
  obtain ⟨R,_,hit⟩ := ordinary
  obtain ⟨S,grid,more⟩ := short
  have a := (six_case large hit).1
  have b := (quick_case large grid.2.2 more).1
  omega

theorem all_windows {K : Nat} (large : 432 ≤ K) :
    (listed K).Nodup ∧ (listed K).length = totalCount K ∧
    ∀ r, r ∈ listed K ↔ ordinaryWidth K r ∨ shortWidth K r := by
  obtain ⟨first,num,all⟩ := all_ordinary large
  obtain ⟨second,len,rest⟩ := all_short large
  rw [listed,List.nodup_append,List.length_append,num,len]
  refine ⟨⟨first,second,?_⟩,rfl,?_⟩
  · intro r a s b
    exact Nat.ne_of_gt (separated large ((all _).mp a) ((rest _).mp b))
  · intro r
    rw [List.mem_append,all,rest]

def Step (p d : Nat) := ∃ threshold, ∀ K ≥ threshold, totalCount (K+p) = totalCount K + d

theorem iterate {f : Nat → Nat} {p d first K : Nat}
    (law : ∀ k ≥ first, f (k+p) = f k + d) (start : first ≤ K) (j : Nat) :
    f (K+p*j) = f K + d*j := by
  induction j with
  | zero => simp
  | succ j ih =>
    rw [Nat.mul_succ,←Nat.add_assoc,law _ (by omega),ih,Nat.mul_succ,Nat.add_assoc]

theorem late {K : Nat} (large : 460 ≤ K) :
    totalCount K = count K + quickCount K := by
  simp [totalCount,ordinaryCount,shortCount,show ¬K<442 by omega,show ¬K<445 by omega,
    show ¬K<456 by omega,show ¬K<458 by omega,show ¬K=458 by omega,show ¬K<460 by omega]

theorem recurrence (K : Nat) (large : 460 ≤ K) :
    totalCount (K+377) = totalCount K + 364 := by
  have same : count (K+377) = count K := by unfold count; split <;> split <;> omega
  have more : quickCount (K+377) = quickCount K + 364 :=
    iterate (f:=quickCount) (p:=29) (d:=28) (fun _ e => quick_counts e) large 13
  rw [late (by omega),late large,same,more,Nat.add_assoc]

theorem sharp_recurrence (K : Nat) (large : 458 ≤ K) :
    totalCount (K+377) = totalCount K + 364 := by
  rcases (show K=458 ∨ K=459 ∨ 460 ≤ K by omega) with rfl|rfl|h
  · decide +kernel
  · decide +kernel
  · exact recurrence K h

theorem onset (j start : Nat) :
    (∀ K ≥ start, totalCount (K+377*j) = totalCount K + 364*j) ↔ j=0 ∨ 458 ≤ start := by
  constructor
  · intro law
    by_cases high : 458 ≤ start
    · exact Or.inr high
    left
    cases j with
    | zero => rfl
    | succ j =>
      have a := law 457 (by omega)
      rw [Nat.mul_succ,Nat.mul_succ 364,show 457+(377*j+377)=834+377*j by omega] at a
      have b := iterate sharp_recurrence (K:=834) (by decide) j
      have startBad : totalCount 834 = totalCount 457 + 365 := by decide +kernel
      omega
  · rintro (rfl|large)
    · simp
    · exact fun K h => iterate sharp_recurrence (by omega) j

theorem ratio {p d : Nat} (law : Step p d) : 29*d = 28*p := by
  obtain ⟨start,h⟩ := law
  let base := start+460
  have a : totalCount (base+p*377) = totalCount base + d*377 :=
    iterate h (K:=base) (by unfold base; omega) 377
  have b := iterate recurrence (K:=base) (by unfold base; omega) p
  rw [Nat.mul_comm p 377] at a
  omega

theorem periodic {p d : Nat} (law : Step p d) :
    ∃ threshold, ∀ K ≥ threshold, count (K+p) = count K := by
  have fee := ratio law
  obtain ⟨start,h⟩ := law
  let base := start+460
  have div : p = 29*(p/29) := by omega
  have price : d = 28*(p/29) := by omega
  refine ⟨base,?_⟩
  intro K large
  have enough : 460 ≤ K := by unfold base at large; omega
  have quick := iterate (f:=quickCount) (p:=29) (d:=28) (fun _ e => quick_counts e) enough (p/29)
  rw [←div,←price] at quick
  have total := h K (by unfold base at large; omega)
  rw [late (by omega),late enough,quick] at total
  omega

theorem gap {p d : Nat} (law : Step p d) : 13 ∣ p := by
  obtain ⟨base,h⟩ := periodic law
  have a := h (13*base+2) (by omega)
  have b := h (13*base+5) (by omega)
  have first : count (13*base+2) = 5 := by unfold count; split <;> omega
  have last : count (13*base+5) = 5 := by unfold count; split <;> omega
  rw [first] at a
  rw [last] at b
  rw [Nat.dvd_iff_mod_eq_zero]
  unfold count at a b
  split at a <;> split at b <;> omega

theorem least_step (p d : Nat) : Step p d ↔ ∃ j, p=377*j ∧ d=364*j := by
  constructor
  · intro law
    have div := gap law
    rw [Nat.dvd_iff_mod_eq_zero] at div
    have fee := ratio law
    exact ⟨p/377,by omega,by omega⟩
  · rintro ⟨j,rfl,rfl⟩
    exact ⟨460,fun K large => iterate recurrence large j⟩

end Langton.Exclusion.Radius.Joint.Interval
