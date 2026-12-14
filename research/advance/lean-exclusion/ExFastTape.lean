import ExFastKernel
import ExBridge

/-! Time stamps and signed-coordinate semantics of the second simulator.
    Bytes from a previous replay are strictly below the current stamp. -/

namespace Langton.Exclusion.Fast

structure Safe (a : ByteArray) (j : Nat) : Prop where
  size : a.size = width*width
  values : ∀ i (hi : i < a.size), (a.get i hi).toNat ≤ j

theorem virgin : Safe blankBytes 0 := by
  refine ⟨blank_size,?_⟩
  intro i hi
  simp [blankBytes,ByteArray.get]

theorem Safe.raise {a : ByteArray} {j k : Nat} (h : Safe a j) (le : j ≤ k) : Safe a k :=
  ⟨h.size,fun i hi => Nat.le_trans (h.values i hi) le⟩

theorem set_size (a : ByteArray) (t : UInt8) (i : Nat) (hi : i < a.size) :
    (a.set i t hi).size = a.size := by cases a; simp [ByteArray.set,ByteArray.size]

theorem set_get (a : ByteArray) (t : UInt8) (i j : Nat) (hi : i < a.size) (hj : j < a.size) :
    (a.set i t hi).get j (by rw [set_size]; exact hj) =
      if i = j then t else a.get j hj := by
  cases a
  exact Array.getElem_set hi _

theorem Safe.set {a : ByteArray} {j : Nat} (h : Safe a j)
    {i : Nat} {t : UInt8} (hi : i < a.size) (ht : t.toNat ≤ j) : Safe (a.set i t hi) j := by
  refine ⟨(set_size ..).trans h.size,?_⟩
  intro k hk
  have bound : k < a.size := by rw [set_size] at hk; exact hk
  rw [set_get a t i k hi bound]
  split
  · exact ht
  · exact h.values _ bound

theorem Safe.paint {a : ByteArray} {j : Nat} (h : Safe a j)
    {t : UInt8} (ht : t.toNat ≤ j) (s : Shape) : Safe (Fast.paint t s a) j := by
  induction s generalizing a with
  | nil => exact h
  | cons p s ih =>
    rw [Fast.paint]
    apply ih
    unfold writeOne
    split
    · exact h.set _ ht
    · exact h

theorem laminar {a : ByteArray} {t : UInt8} (h : Safe a (t.toNat-1))
    (pos : 0 < t.toNat) (p : Site) : probe a t p = false := by
  unfold probe
  split
  · split
    · rename_i hp
      have := h.values _ hp
      rw [Bool.eq_false_iff,ne_eq,beq_iff_eq]
      intro eq
      rw [eq] at this
      omega
    · rfl
  · rfl

theorem probe_set {a : ByteArray} {p : Site} (f : fitting p.1 p.2)
    (hi : location p.1 p.2 < a.size) (v t : UInt8) (q : Site) :
    probe (a.set (location p.1 p.2) v hi) t q =
      if q = p then (v == t) else probe a t q := by
  by_cases eq : q = p
  · subst q
    unfold probe
    have ok : location p.1 p.2 < (a.set (location p.1 p.2) v hi).size := by rw [set_size]; exact hi
    rw [if_pos f,dif_pos ok,set_get _ _ _ _ hi hi,if_pos rfl,if_pos rfl]
  rw [if_neg eq]
  by_cases fq : fitting q.1 q.2 = true
  · have ne : location p.1 p.2 ≠ location q.1 q.2 := by
      intro h
      have z := (fit_addr f fq).mp h
      exact eq (Prod.ext z.1 z.2).symm
    unfold probe
    rw [if_pos fq,if_pos fq]
    by_cases inside : location q.1 q.2 < a.size
    · have ok : location q.1 q.2 < (a.set (location p.1 p.2) v hi).size := by
        rw [set_size]; exact inside
      rw [dif_pos ok,dif_pos inside,set_get _ _ _ _ hi inside,if_neg ne]
    · have out : ¬location q.1 q.2 < (a.set (location p.1 p.2) v hi).size := by
        rw [set_size]; exact inside
      rw [dif_neg out,dif_neg inside]
  · simp [probe,fq]

theorem probe_paint {a : ByteArray} {s : Shape} (sz : a.size = width*width) (fit : fits s)
    (t : UInt8) (q : Site) :
    probe (paint t s a) t q = (s.contains q || probe a t q) := by
  induction s generalizing a with
  | nil => simp [paint]
  | cons p s ih =>
    simp only [fits,List.all_cons,Bool.and_eq_true] at fit
    obtain ⟨f,fs⟩ := fit
    have hi := (Bool.and_eq_true _ _ |>.mp (site_valid sz f)).2
    have lim : location p.1 p.2 < a.size := of_decide_eq_true hi
    rw [paint,writeOne,dif_pos lim,ih ((set_size ..).trans sz) fs,probe_set f lim]
    by_cases eq : q = p
    · simp [eq]
    · simp [eq]

theorem inside_nat {p : UInt32} (h : inside p) :
    768 ≤ p.toNat ∧ p.toNat < 589056 ∧ 0 < p.toNat%768 ∧ p.toNat%768 < 767 := by
  simp [inside,UInt32.le_iff_toNat_le,UInt32.lt_iff_toNat_lt,UInt32.toNat_mod] at h
  omega

theorem position_fits {p : UInt32} (h : inside p) :
    fitting (cell p).1 (cell p).2 = true ∧ location (cell p).1 (cell p).2 = p.toNat := by
  have := inside_nat h
  simp only [cell,fitting,location,decide_eq_true_eq]
  omega

theorem small_direction {d : UInt32} (h : d.toNat < 4) :
    d = 0 ∨ d = 1 ∨ d = 2 ∨ d = 3 := by
  simp only [← UInt32.toNat_inj]
  simp
  omega

theorem dir_eq {d : UInt32} (h : d.toNat < 4) (b : Bool) :
    (nextDir d b).toNat = turn d.toNat b := by
  rcases small_direction h with rfl | rfl | rfl | rfl <;> cases b <;> decide

theorem move_eq {p d : UInt32} (ok : inside p) (dir : d.toNat < 4) :
    cell (move p d) = advance (cell p) d.toNat := by
  have := inside_nat ok
  rcases small_direction dir with rfl | rfl | rfl | rfl <;>
    apply Prod.ext <;> simp [move,cell,advance,UInt32.toNat_add,UInt32.toNat_sub] <;> omega

def image (t : UInt8) (a : ByteArray) (p d : UInt32) (hist : Nat) : State :=
  ⟨⟨cell p,d.toNat,hist⟩,probe a t⟩

theorem observer {a : ByteArray} {p : UInt32} (t : UInt8) (d : UInt32)
    (h : inside p) (hi : p.toNat < a.size) (hist : Nat) :
    black (image t a p d hist) = (a.get p.toNat hi == t) := by
  obtain ⟨f,idx⟩ := position_fits h
  show probe a t (cell p) = _
  simp [probe,f,idx,hi]

theorem step_image {a : ByteArray} {p d : UInt32} {t : UInt8}
    (inRange : inside p) (hi : p.toNat < a.size) (dir : d.toNat < 4)
    (pos : 0 < t.toNat) (hist : Nat) :
    let b := a.get p.toNat hi == t
    let u := nextDir d b
    let new := a.set p.toNat (if b then 0 else t) hi
    step (image t a p d hist) =
      image t new (move p u) u (remember hist (if b then 1 else 0)) := by
  dsimp
  let b := a.get p.toNat hi == t
  have e := dir_eq dir b
  have dv : (nextDir d b).toNat < 4 := by rw [e]; exact Nat.mod_lt _ (by decide)
  have hd : (step (image t a p d hist)).head =
      ⟨cell (move p (nextDir d b)),(nextDir d b).toNat,remember hist (if b then 1 else 0)⟩ := by
    rw [step,nextHead,observer _ _ inRange hi,move_eq inRange dv,e]
    rfl
  apply State.mk.injEq .. |>.mpr
  refine ⟨hd,?_⟩
  funext q
  change flip (cell p) (probe a t) q = probe (a.set p.toNat (if b then 0 else t) hi) t q
  obtain ⟨f,idx⟩ := position_fits inRange
  have hi' : location (cell p).1 (cell p).2 < a.size := by rw [idx]; exact hi
  have u := probe_set f hi' (if b then 0 else t) t q
  simp only [idx] at u
  rw [u,flip]
  split
  · have read : probe a t (cell p) = b := observer t d inRange hi hist
    rw [read]
    have nz : (0 : UInt8) ≠ t := by intro e; subst t; simp at pos
    cases b <;> simp [nz]
  · rfl

end Langton.Exclusion.Fast
