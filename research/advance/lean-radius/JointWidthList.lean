import JointTieFamilies

/-! Finite lists of the tied widths for a fixed budget. -/

namespace Langton.Exclusion.Radius.Joint.Interval

def ordinaryWidth (K r : Nat) := ∃ R, onGrid K R r ∧ six K R r
def shortWidth (K r : Nat) := ∃ R, onGrid K R r ∧ quick K R r

theorem by_pieces {K r : Nat} (large : 459 ≤ K) :
    ordinaryWidth K r ↔ ∃ k, pieceOne K k r ∨ pieceFive K k r := by
  have ok : 432 ≤ K := by omega
  constructor
  · rintro ⟨R,_,hit⟩
    exact ⟨n R,(two_pieces ok).mp hit⟩
  · rintro ⟨k,h⟩
    have hit : six K (140+2*k) r := by
      unfold six
      rw [show n (140+2*k) = k by unfold n; omega]
      exact (two_pieces ok).mpr h
    have enough := (six_case ok hit).2
    refine ⟨_,⟨?_,?_,(test ok).mp ⟨Nat.le_of_eq hit,Nat.le_of_lt enough⟩⟩,hit⟩
    all_goals
      simp only [lower,firstWidth]
      rcases h with a|a
      · unfold pieceOne H at a; omega
      · unfold pieceFive H at a; omega

theorem shifted {K r x : Nat} (large : 459 ≤ K) :
    ordinaryWidth (K+13*x) r ↔ ∃ v, ordinaryWidth K v ∧ v+14976*x = r := by
  have amount : H (K+13*x) = H K + 89856*x := by unfold H; omega
  have big : 180000 ≤ H K := by unfold H; omega
  rw [by_pieces (by omega)]
  constructor
  · rintro ⟨k,h⟩
    have room : 144*x ≤ k ∧ 14976*x ≤ r := by
      rcases h with a|a
      · unfold pieceOne at a; omega
      · unfold pieceFive at a; omega
    obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le room.1
    obtain ⟨v,rfl⟩ := Nat.exists_eq_add_of_le room.2
    refine ⟨v,(by_pieces large).mpr ⟨j,?_⟩,by omega⟩
    rcases h with a|a
    · left; unfold pieceOne at *; omega
    · right; unfold pieceFive at *; omega
  · rintro ⟨v,h,rfl⟩
    obtain ⟨k,a|a⟩ := (by_pieces large).mp h
    · exact ⟨k+144*x,Or.inl (by unfold pieceOne at *; omega)⟩
    · exact ⟨k+144*x,Or.inr (by unfold pieceFive at *; omega)⟩

def fromOne (K i : Nat) : Option Nat :=
  let k := (H K-160411)/624-i
  let r := (H K-150966-104*k)/5
  if 104*k+1888 < r ∧ r < 104*k+3079 ∧ 150966+104*k+5*r = H K
    then some r else none

def fromFive (K i : Nat) : Option Nat :=
  let k := (H K-172693)/624-i
  let r := H K-167740-520*k
  if 104*k+4952 < r ∧ r < 104*k+6416 ∧ 167740+520*k+r = H K
    then some r else none

def sample (K : Nat) :=
  (List.range 10).filterMap (fromOne K) ++ (List.range 3).filterMap (fromFive K)

theorem lookup_one (K r : Nat) :
    r ∈ (List.range 10).filterMap (fromOne K) ↔ ∃ k, pieceOne K k r := by
  simp only [List.mem_filterMap,List.mem_range]
  constructor
  · rintro ⟨i,_,h⟩
    refine ⟨(H K-160411)/624-i,?_⟩
    unfold fromOne at h
    simp only at h
    split at h
    · rename_i a
      rw [←Option.some.inj h]
      exact a
    · contradiction
  · rintro ⟨k,h⟩
    unfold pieceOne at h
    refine ⟨(H K-160411)/624-k,by omega,?_⟩
    simp only [fromOne,show (H K-160411)/624-((H K-160411)/624-k) = k by omega,
      show (H K-150966-104*k)/5 = r by omega,if_pos h]

theorem lookup_five (K r : Nat) :
    r ∈ (List.range 3).filterMap (fromFive K) ↔ ∃ k, pieceFive K k r := by
  simp only [List.mem_filterMap,List.mem_range]
  constructor
  · rintro ⟨i,_,h⟩
    refine ⟨(H K-172693)/624-i,?_⟩
    unfold fromFive at h
    simp only at h
    split at h
    · rename_i a
      rw [←Option.some.inj h]
      exact a
    · contradiction
  · rintro ⟨k,h⟩
    unfold pieceFive at h
    refine ⟨(H K-172693)/624-k,by omega,?_⟩
    simp only [fromFive,show (H K-172693)/624-((H K-172693)/624-k) = k by omega,
      show H K-167740-520*k = r by omega,if_pos h]

theorem sample_exact {K : Nat} (large : 459 ≤ K) (r : Nat) :
    r ∈ sample K ↔ ordinaryWidth K r := by
  rw [sample,List.mem_append,lookup_one,lookup_five,by_pieces large]
  constructor
  · rintro (⟨k,h⟩|⟨k,h⟩)
    · exact ⟨k,Or.inl h⟩
    · exact ⟨k,Or.inr h⟩
  · rintro ⟨k,h|h⟩
    · exact Or.inl ⟨k,h⟩
    · exact Or.inr ⟨k,h⟩

def count (K : Nat) := if 2 ≤ K%13 ∧ K%13 ≤ 5 then 5 else 4

set_option maxHeartbeats 3000000 in
theorem base_counts : ∀ i : Fin 13, let K := 459+i.val
    (sample K).Nodup ∧ (sample K).length = count K := by decide +kernel

theorem map_distinct {xs : List Nat} {f : Nat → Nat} (ok : xs.Nodup)
    (inj : ∀ x y, f x = f y → x=y) : (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨notIn,rest⟩ := List.nodup_cons.mp ok
    rw [List.map_cons]
    refine List.nodup_cons.mpr ⟨?_,ih rest⟩
    intro seen
    obtain ⟨y,mem,same⟩ := List.mem_map.mp seen
    exact notIn ((inj _ _ same) ▸ mem)

def base (K : Nat) := 459+(K-459)%13
def cycles (K : Nat) := (K-459)/13
def widths (K : Nat) := (sample (base K)).map (· + 14976*cycles K)

theorem widths_complete {K : Nat} (large : 459 ≤ K) :
    (widths K).Nodup ∧ (widths K).length = count K ∧
      ∀ r, r ∈ widths K ↔ ordinaryWidth K r := by
  have eq : base K + 13*cycles K = K := by unfold base cycles; omega
  have start : 459 ≤ base K := by unfold base; omega
  have same : count (base K) = count K := by unfold count base; split <;> split <;> omega
  have info : (sample (base K)).Nodup ∧ (sample (base K)).length = count (base K) :=
    base_counts ⟨(K-459)%13,by omega⟩
  unfold widths
  refine ⟨map_distinct info.1 (by intro x y; omega),?_,?_⟩
  · rw [List.length_map,info.2,same]
  intro r
  rw [List.mem_map]
  have z := shifted (K:=base K) (r:=r) (x:=cycles K) start
  rw [eq] at z
  simp only [sample_exact start,z]

end Langton.Exclusion.Radius.Joint.Interval
