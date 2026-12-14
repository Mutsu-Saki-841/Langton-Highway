import ExValues

/-! The small numerical table in PROOF.md, including all index offsets. -/

namespace Langton.Exclusion

structure Report where
  mask : Nat
  size : Nat
  base : Site
  shift : Nat
  onset : Nat
  five : Nat
  ten : Nat
deriving DecidableEq

def reports : List Report :=
  [⟨0x1176,7,(-150,-123),3,34755,520,12846⟩,
   ⟨0x1437,7,(-149,-123),3,25711,293,8205⟩,
   ⟨0x1CE8,7,(-153,-122),3,26603,302,8431⟩,
   ⟨0x1CFB,10,(-153,-122),3,26599,302,8433⟩,
   ⟨0x453A,7,(-151,-122),3,25707,288,8073⟩,
   ⟨0x639C,8,(-151,-124),3,28379,359,9526⟩,
   ⟨0x6E3E,10,(-147,-128),3,50459,979,21119⟩,
   ⟨0x738C,8,(-151,-124),3,27839,342,9206⟩,
   ⟨0x7DEF,13,(-147,-126),3,44599,855,18197⟩,
   ⟨0x9602,5,(-145,-128),2,26399,312,8531⟩,
   ⟨0x9603,6,(-145,-128),2,26395,314,8539⟩,
   ⟨0x9606,6,(-145,-128),2,26391,311,8524⟩,
   ⟨0x96CE,9,(-145,-128),2,26387,311,8527⟩,
   ⟨0xA3C8,7,(-147,-126),2,33799,500,12306⟩,
   ⟨0xE8C1,7,(-148,-125),2,36435,601,13705⟩,
   ⟨0xEFFC,13,(-146,-126),2,32779,506,11889⟩,
   ⟨0xF273,10,(-151,-122),2,25795,301,8188⟩,
   ⟨0x4238,5,(-152,-123),3,128776,2637,53682⟩]

def shortReport (j : Fin 17) : Report :=
  ⟨(Short.row j).mask,(shortCase j).1.length,(shortCase j).2,offset j,
    Short.E j (offset j),Motif.shortTotal j (offset j),Short.D j (offset j)⟩

def deepReport : Report :=
  ⟨0x4238,deepCase.1.length,deepCase.2,3,Deep.E 3,Motif.deepTotal 3,Deep.D 3⟩

set_option maxHeartbeats 1300000 in
theorem arithmetic :
    reports = (List.finRange 17).map shortReport ++ [deepReport] ∧
    reports.map (fun r => (decoded r.mask,r.base)) = special ∧
    ∀ r ∈ reports, (decoded r.mask).length = r.size ∧ (decoded r.mask).Nodup := by
  decide +kernel

theorem report_values {r : Report} (h : r ∈ reports) :
    Values (seed (translates (decoded r.mask) r.base)) r.onset r.five r.ten := by
  rw [arithmetic.1,List.mem_append,List.mem_singleton] at h
  rcases h with a | rfl
  · obtain ⟨j,_,rfl⟩ := List.mem_map.mp a
    have e := short_values j 0
    rw [show later (shortCase j).2 0 = (shortCase j).2 by simp [later]] at e
    exact e
  · have e := deep_values 0
    rw [show later deepCase.2 0 = deepCase.2 by simp [later]] at e
    exact e

end Langton.Exclusion
