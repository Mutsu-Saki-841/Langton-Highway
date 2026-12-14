import JointWidthList

/-! The short endpoint is tied on an arithmetic progression of widths. -/

namespace Langton.Exclusion.Radius.Joint.Interval

def endWidth (K : Nat) := 1152*K-51192

theorem quick_absolute {K r : Nat} (large : 459 ≤ K) :
    shortWidth K r ↔ firstWidth K ≤ r ∧ r ≤ endWidth K ∧
      ∃ j, 43393+116*j+r = H K := by
  have ok : 432 ≤ K := by omega
  constructor
  · rintro ⟨R,mem,hit⟩
    obtain ⟨brief,_,eq⟩ := quick_case ok mem.2.2 hit
    refine ⟨mem.2.1,?_,m R,eq⟩
    unfold H at brief; unfold endWidth; omega
  · rintro ⟨late,low,j,eq⟩
    have brief : 149078+6*r ≤ H K := by unfold H; unfold endWidth at low; omega
    have room : lower K ≤ 141+2*j := by
      unfold H at brief eq
      unfold lower; omega
    have hit : quick K (141+2*j) r := by
      unfold quick U
      rw [show m (141+2*j)=j by unfold m; omega]
      omega
    have left := (short_branch (R:=141+2*j) ok brief).1
    exact ⟨_,⟨room,late,(test ok).mp ⟨Nat.le_of_lt left,Nat.le_of_eq hit⟩⟩,hit⟩

def quickCount (K : Nat) := (endWidth K - quickWidth K)/116+1
def quickWidths (K : Nat) := (List.range (quickCount K)).map (fun i => quickWidth K+116*i)

theorem beginning {K : Nat} (large : 460 ≤ K) :
    firstWidth K ≤ quickWidth K ∧ quickWidth K < firstWidth K+116 ∧
    quickWidth K ≤ endWidth K ∧ 43393+116*quickIndex K+quickWidth K = H K := by
  unfold quickWidth quickIndex endWidth firstWidth H
  omega

theorem quick_counts {K : Nat} (large : 460 ≤ K) :
    quickCount (K+29) = quickCount K + 28 := by
  have start := (repeat_quick large).2
  have finish := (beginning large).2.2.1
  have gap : endWidth (K+29) = endWidth K + 33408 := by unfold endWidth; omega
  unfold quickCount
  omega

theorem quick_complete {K : Nat} (large : 460 ≤ K) :
    (quickWidths K).Nodup ∧ (quickWidths K).length = quickCount K ∧
      ∀ r, r ∈ quickWidths K ↔ shortWidth K r := by
  unfold quickWidths
  refine ⟨map_distinct (List.nodup_range) (by intro x y; omega),?_,?_⟩
  · rw [List.length_map,List.length_range]
  intro r
  rw [quick_absolute (by omega),List.mem_map]
  obtain ⟨first,low,below,paid⟩ := beginning large
  have room : endWidth K +43393 ≤ H K := by unfold endWidth H; omega
  constructor
  · rintro ⟨i,h,rfl⟩
    rw [List.mem_range,quickCount] at h
    exact ⟨by omega,by omega,quickIndex K-i,by omega⟩
  · rintro ⟨h,endAt,j,eq⟩
    refine ⟨quickIndex K-j,List.mem_range.mpr ?_,?_⟩
    · unfold quickCount; omega
    · omega

end Langton.Exclusion.Radius.Joint.Interval
