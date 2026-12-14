import NineScoreSym

/-! Finite sums in core Lean. Lists are used as finite covers, and may
contain extra points where the summand vanishes. -/
namespace Langton.Nine.Global
open Entry Windows
set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

theorem clean (l : List Point) : l.eraseDups.Nodup := by
  suffices ∀ a : List Point, a.Nodup →
      (List.eraseDupsBy.loop (· == ·) l a).Nodup from this [] (by simp)
  induction l with
  | nil =>
    intro a h
    rw [List.eraseDupsBy.loop.eq_1]
    exact h.perm (List.reverse_perm _).symm
  | cons x xs ih =>
    intro a h
    rw [List.eraseDupsBy.loop.eq_2]
    cases e : a.any (x == ·) with
    | true => exact ih a h
    | false =>
      apply ih (x :: a)
      refine List.nodup_cons.mpr ⟨?_,h⟩
      intro mem
      have : a.any (x == ·) = true := List.any_eq_true.mpr ⟨x,mem,by simp⟩
      simp [e] at this

theorem sumPerm {l t : List Int} (perm : l.Perm t) : l.sum = t.sum := by
  induction perm with
  | nil => rfl
  | cons x _ h => simp [h]
  | swap x y l => simp only [List.sum_cons]; omega
  | trans _ _ h g => exact h.trans g

def Covers (f : Point → Int) (l : List Point) : Prop := ∀ z, z ∉ l → f z = 0

def Small (f : Point → Int) : Prop := ∃ l, l.Nodup ∧ Covers f l

theorem sameSum {f : Point → Int} {l t : List Point} (hl : l.Nodup)
    (fl : Covers f l) (ht : t.Nodup) (ft : Covers f t) :
    (l.map f).sum = (t.map f).sum := by
  induction l generalizing f t with
  | nil =>
    have zero : ∀ p, f p = 0 := fun p => fl p (by simp)
    suffices ∀ u : List Point, (u.map f).sum = 0 from (this t).symm
    intro u
    induction u with
    | nil => rfl
    | cons x xs ih => simp [zero,ih]
  | cons x xs ih =>
    obtain ⟨hx,nd⟩ := List.nodup_cons.mp hl
    let g : Point → Int := fun p => if p = x then 0 else f p
    have eraseMap (u : List Point) (hu : x ∉ u) : u.map f = u.map g := by
      apply List.map_congr_left
      intro p hp
      have ne : p ≠ x := fun e => hu (e ▸ hp)
      simp [g, ne]
    have cv : Covers g xs := by
      intro p hp
      by_cases e : p = x
      · simp [g,e]
      · simp [g,e,fl p (by simp [e,hp])]
    have ce : Covers g (t.erase x) := by
      intro p hp
      by_cases e : p = x
      · simp [g,e]
      · simp only [List.mem_erase_of_ne e] at hp
        simp [g,e,ft p hp]
    have q := ih nd cv (ht.erase x) ce
    rw [← eraseMap xs hx,← eraseMap (t.erase x) ht.not_mem_erase] at q
    rw [List.map_cons,List.sum_cons,q]
    by_cases h : x ∈ t
    · exact (sumPerm ((List.perm_cons_erase h).map f)).symm
    · rw [List.erase_of_not_mem h,ft x h,Int.zero_add]

open Classical in
noncomputable def total (f : Point → Int) : Int :=
  if h : Small f then ((Classical.choose h).map f).sum else 0

theorem total_on {f : Point → Int} {l : List Point} (nd : l.Nodup) (h : Covers f l) :
    total f = (l.map f).sum := by
  have sm : Small f := ⟨l,nd,h⟩
  unfold total
  rw [dif_pos sm]
  exact sameSum (Classical.choose_spec sm).1 (Classical.choose_spec sm).2 nd h

theorem total_nonneg (f : Point → Int) (lo : ∀ p, 0 ≤ f p) : 0 ≤ total f := by
  suffices ∀ l : List Point, 0 ≤ (l.map f).sum by
    unfold total
    split
    · apply this
    · omega
  intro l
  induction l with
  | nil => simp
  | cons p l ih => simp only [List.map_cons,List.sum_cons]; have := lo p; omega

theorem subtract {f g : Point → Int} (hf : Small f) (hg : Small g)
    {l : List Point} (nd : l.Nodup) (h : Covers (fun p => g p - f p) l) :
    total g - total f = (l.map (fun p => g p - f p)).sum := by
  obtain ⟨a,_,fa⟩ := hf
  obtain ⟨b,_,gb⟩ := hg
  let s := (a ++ b).eraseDups
  have ns : s.Nodup := clean _
  have fs : Covers f s := fun p hp => fa p (fun e => hp (by simp [s,e]))
  have gs : Covers g s := fun p hp => gb p (fun e => hp (by simp [s,e]))
  have both : Covers (fun p => g p - f p) s := by
    intro p hp
    simp [gs p hp,fs p hp]
  rw [total_on ns gs,total_on ns fs,← sameSum ns both nd h]
  suffices ∀ u : List Point, (u.map g).sum - (u.map f).sum =
      (u.map (fun p => g p - f p)).sum from this s
  intro u
  induction u with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons]
    omega

end Langton.Nine.Global
