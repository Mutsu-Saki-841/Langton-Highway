import ExRays
import ExBoxKernel
import ExWhitePath

/-! A first-contact cover for every placement, including arbitrarily
    many untouched cells and arbitrarily distant anchors. -/

namespace Langton.Exclusion

theorem mem_distinct {α : Type} [BEq α] [Hashable α] [LawfulBEq α] [LawfulHashable α]
    {l : List α} {p : α} : p ∈ distinct l ↔ p ∈ l := by
  rw [←List.contains_iff_mem,distinct,Std.HashSet.contains_toList,Std.HashSet.contains_ofList,
    List.contains_iff_mem]

private theorem seen {x y : Int} {d n : Nat} {a : ByteArray} {acc : List Site}
    (complete : preludePath n x y d a acc ≠ []) (hist : Nat) (q : Site)
    (appears : q ∈ acc ∨ ∃ i < n, q = (Mark.run i (view x y d hist a)).head.pos) :
    q ∈ preludePath n x y d a acc := by
  induction n generalizing x y d a hist acc with
  | zero => simpa [preludePath] using appears
  | succ n ih =>
    rw [preludePath] at complete ⊢
    split at complete
    · rename_i h
      rw [if_pos h]
      apply ih complete (storeBit hist (lookup a x y))
      rcases appears with cur | ⟨i,hi,e⟩
      · exact Or.inl (List.mem_cons_of_mem _ cur)
      · cases i with
        | zero => exact Or.inl (List.mem_cons.mpr (Or.inl e))
        | succ i =>
          refine Or.inr ⟨i,by omega,?_⟩
          rw [step_view h]
          exact e
    · contradiction

def blankPos (n : Nat) : Site := (run n allWhite).head.pos

theorem before_mem {i : Nat} (h : i < horizon) : blankPos i ∈ blankSites := by
  have comp : before ≠ [] := White.before_ne
  rw [blankSites,mem_distinct]
  apply seen comp 1
  refine Or.inr ⟨i,h,?_⟩
  have eq : view 0 0 0 1 blankBytes = allWhite := by rw [view,blank_view]; rfl
  rw [eq,(same_run _ _).1]
  rfl

theorem initial_height (i : Nat) (hi : i < 104) : 0 ≤ level (blankPos (9977+i)) :=
  White.height i hi

theorem blank_shift (i : Nat) (hi : 9977 ≤ i) (n : Nat) :
    blankPos (i+104*n) = later (blankPos i) n := White.displacement i hi n

theorem distant {t : Nat} (hi : horizon ≤ t) :
    ∃ z ∈ blankSites, frontier ≤ level z ∧ ∃ j, blankPos t = later z j := by
  let i := (t-17361)%104
  let j := (t-17361)/104
  have low : i < 104 := Nat.mod_lt _ (by decide)
  have eq : t = (17361+i)+104*j := by unfold horizon at hi; unfold i j; omega
  refine ⟨blankPos (17361+i),before_mem (by unfold horizon; omega),?_,j,?_⟩
  · have el := initial_height i low
    rw [show 17361+i = (9977+i)+104*71 by omega,blank_shift _ (by omega)]
    unfold frontier level later at *
    omega
  · conv => lhs; rw [eq]
    exact blank_shift _ (by omega) _

theorem unchanged {s t : State} (head : s.head = t.head)
    (h : ∀ i, s.tape (run i t).head.pos = t.tape (run i t).head.pos)
    (n : Nat) : bit (run n s) = bit (run n t) := by
  induction n generalizing s t with
  | zero =>
    have e : black s = black t := by rw [black,black,head]; exact h 0
    simp [run,bit,e]
  | succ n ih =>
    have e : black s = black t := by rw [black,black,head]; exact h 0
    apply ih (s:=step s) (t:=step t)
    · simp only [step,head,e]
    · intro i
      change flip s.head.pos s.tape _ = flip t.head.pos t.tape _
      have h0 : s.tape t.head.pos = t.tape t.head.pos := h 0
      rw [head,flip,flip,h0]
      split
      · rfl
      · exact h (i+1)

theorem inactive {s : Shape} (h : ∀ i, (seed s).tape (blankPos i) = false) :
    Certified (seed s) := by
  refine ⟨9977,⟨0,?_⟩,Nat.le_trans (cost_le ..) (by decide)⟩
  intro i
  rw [unchanged (t:=allWhite) (s:=seed s) rfl h,White.reads,Nat.zero_add]

theorem as_front {s : Shape} {p : Site} (mem : p ∈ anchors s)
    (bound : frontier ≤ level p) (k : Nat) :
    ∃ b ∈ boundary s, ∃ j, later p k = later b j := by
  refine ⟨normalize p,?_,(level p-frontier).toNat/4 + k,?_⟩
  · rw [boundary,mem_distinct]
    exact List.mem_map.mpr ⟨p,List.mem_filter.mpr ⟨mem,decide_eq_true bound⟩,rfl⟩
  · apply Prod.ext <;> simp only [later,normalize] <;> omega

theorem anchors_mem {s : Shape} {p q : Site} (hp : p ∈ blankSites) (hq : q ∈ s) :
    minus p q ∈ anchors s :=
  List.mem_flatMap.mpr ⟨p,hp,List.mem_map.mpr ⟨q,hq,rfl⟩⟩

theorem first_contact {s : Shape} (ok : nonnegative s) (p : Site) :
    Certified (seed (translates s p)) ∨ p ∈ direct s ∨
      ∃ b ∈ boundary s, ∃ j, p = later b j := by
  by_cases avoid : ∀ t, (seed (translates s p)).tape (blankPos t) = false
  · exact Or.inl (inactive avoid)
  right
  obtain ⟨t,hit⟩ := Classical.not_forall.mp avoid
  change ¬(translates s p).contains (blankPos t) = false at hit
  rw [Bool.not_eq_false,List.contains_iff_mem,translates,List.mem_map] at hit
  obtain ⟨q,hq,e⟩ := hit
  have diff : p = minus (blankPos t) q := by
    rw [←e]
    simp [minus,plus]
  by_cases early : t < horizon
  · have mem : p ∈ anchors s := diff.symm ▸ anchors_mem (before_mem early) hq
    by_cases small : level p < frontier
    · left; rw [direct,mem_distinct]
      exact List.mem_filter.mpr ⟨mem,decide_eq_true small⟩
    · right
      simpa only [show later p 0 = p by simp [later]] using as_front mem (Int.le_of_not_gt small) 0
  · right
    obtain ⟨z,hz,here,j,loc⟩ := distant (Nat.le_of_not_gt early)
    have v : 0 ≤ q.1+q.2 := of_decide_eq_true (List.all_eq_true.mp ok _ hq)
    have eq : p = later (minus z q) j := by
      rw [diff,loc]
      apply Prod.ext <;> simp only [later,minus] <;> omega
    rw [eq]
    exact as_front (anchors_mem hz hq) (by unfold level minus at *; omega) j

end Langton.Exclusion
