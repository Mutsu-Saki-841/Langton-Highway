import CountLine

/-! A cover of every optimizer by at most one endpoint per growing
    family and finitely many translations per stationary root. -/

namespace Langton.Exclusion.Radius.Joint.Corner.Ties
open Platform

abbrev Entry := Shape × Site

def Crowd (B R r n : Nat) : Prop :=
  ∃ v, Optimum B R r v ∧ ∃ L : List Entry,
    L.Nodup ∧ L.length = n ∧ ∀ x ∈ L, Point B R r x.1 x.2 v

def heads (B R : Nat) : List Entry :=
  ((List.finRange 17).map fun j => (shortShape j,shortAt j (shortLast B R j))) ++
  ((List.finRange 10).map fun j => (champion,Deep.boxAnchor (j.val+deepLast B R j*10)))

def places (w : Card) (r v : Nat) : List Entry :=
  if w.price r = v then
    (List.range (capacity w r)).map fun k => (decoded w.code,w.atStep k)
  else []

def seats (l : List Card) (r v : Nat) := l.flatMap fun w => places w r v

theorem size_le {L M : List Entry} (nodup : L.Nodup) (sub : ∀ a ∈ L, a ∈ M) :
    L.length ≤ M.length := by
  induction L generalizing M with
  | nil => simp
  | cons a L ih =>
    obtain ⟨fresh,unique⟩ := List.nodup_cons.mp nodup
    have seen := sub a (List.mem_cons_self ..)
    have sub' (b) (h : b ∈ L) : b ∈ M.erase a := by
      have ne : b ≠ a := fun eq => fresh (eq ▸ h)
      exact (List.mem_erase_of_ne ne).mpr (sub b (List.mem_cons_of_mem _ h))
    have n := ih unique sub'
    rw [List.length_erase_of_mem seen] at n
    have := List.length_pos_of_mem seen
    rw [List.length_cons]
    omega

theorem heads_length (B R : Nat) : (heads B R).length = 27 := by
  simp [heads]

theorem seats_length (l : List Card) (r v n : Nat) :
    mass (labels l r) v n = (seats l r v).length + n := by
  induction l generalizing n with
  | nil => simp [seats,mass,labels]
  | cons w l ih =>
    have step : mass (labels (w::l) r) v n =
        mass (labels l r) v (if w.price r = v then capacity w r + n else n) := by
      simp [labels,mass]
    rw [step,ih]
    by_cases hit : w.price r = v
    · simp [seats,places,hit]; omega
    · simp [seats,places,hit]

theorem Limits.fits {d h r B R v} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (opt : Optimum B R r v) {w} (mem : w ∈ d.toList) (fee : w.fee ≤ B)
    {s p} (owns : w.Belongs s p) (room : radius p ≤ R) (eq : v = w.price r) :
    (s,p) ∈ places w r v := by
  rw [places,if_pos eq.symm]
  obtain ⟨rfl,k,fit,rfl⟩ := owns
  refine List.mem_map.mpr ⟨k,List.mem_range.mpr ?_,rfl⟩
  by_cases mobile : w.mobile = true
  · obtain ⟨u,seen,high⟩ := ok.block lo hi mem mobile
    have cap : R < cutoff w r := Nat.lt_of_not_ge fun large => by
      have := ok.upper lo hi opt fee large _ seen
      omega
    have valid := List.all_eq_true.mp ok.good w mem
    simp only [Card.valid,Bool.and_eq_true,decide_eq_true_eq] at valid
    obtain ⟨x,y⟩ := valid.1.2.resolve_right (by simp [mobile])
    rw [Card.atStep,anchor_step x y] at room
    rw [capacity,if_pos mobile]
    omega
  · have eqk := fit.resolve_left mobile
    simp [capacity,mobile,eqk]

theorem Limits.all_seats {d h r B R v} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (opt : Optimum B R r v) {s p} (pt : Point B R r s p v) :
    (s,p) ∈ heads B R ∨
    ∃ w ∈ d.toList, w.fee ≤ B ∧ v = w.price r ∧ (s,p) ∈ places w r v := by
  rcases (ok.winners lo hi opt _ _).mp pt with
      ⟨w,mem,fee,room,owns,eq⟩|⟨j,_,rfl,rfl,_⟩|⟨j,_,rfl,rfl,_⟩
  · exact Or.inr ⟨w,mem,fee,eq,ok.fits lo hi opt mem fee owns room eq⟩
  · exact Or.inl (List.mem_append.mpr (Or.inl
      (List.mem_map.mpr ⟨j,List.mem_finRange _,rfl⟩)))
  · exact Or.inl (List.mem_append.mpr (Or.inr
      (List.mem_map.mpr ⟨j,List.mem_finRange _,rfl⟩)))

theorem Limits.capacity_bound {d h r B R v} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (opt : Optimum B R r v) {L : List Entry} (nodup : L.Nodup)
    (pts : ∀ x ∈ L, Point B R r x.1 x.2 v) :
    L.length ≤ mass (labels d.toList r) v 0 + 27 := by
  rw [seats_length,Nat.add_zero,←heads_length B R,←List.length_append]
  apply size_le nodup
  intro x mem
  rcases ok.all_seats lo hi opt (pts x mem) with first|⟨w,seen,_,_,paid⟩
  · exact List.mem_append.mpr (Or.inr first)
  · exact List.mem_append.mpr (Or.inl (List.mem_flatMap.mpr ⟨w,seen,paid⟩))

end Langton.Exclusion.Radius.Joint.Corner.Ties
