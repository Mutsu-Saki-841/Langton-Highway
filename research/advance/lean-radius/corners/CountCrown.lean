import CountCover

/-! Global sharp multiplicity and complete classification of the
    budget-radius pairs attaining it, at each width 6 to 10. -/

namespace Langton.Exclusion.Radius.Joint.Corner.Ties

def recordList (r : Nat) := (List.range (peak r).count).map (line r)

theorem record_size (r : Nat) : (recordList r).length = (peak r).count := by
  simp [recordList]

theorem distinct (r : Nat) : (recordList r).Nodup := by
  apply List.pairwise_map.mpr
  apply List.Pairwise.imp _ List.nodup_range
  intro i j ne eq
  have a := congrArg (fun p : Entry => p.2.1) eq
  simp only [line,later] at a
  exact ne (by omega)

theorem Limits.recorded {d h r B R} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (zone : inRange B R r) (x : Entry) :
    x ∈ recordList r ↔ Point B R r x.1 x.2 (peak r).score := by
  rw [recordList,List.mem_map,ok.arrangement lo hi zone]
  simp [eq_comm]

theorem Limits.big {d h r B R v} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (opt : Optimum B R r v) {L : List Entry} (nodup : L.Nodup)
    (pts : ∀ x ∈ L, Point B R r x.1 x.2 v)
    (many : (peak r).count ≤ L.length) :
    v = (peak r).score ∧ (peak r).B₁ ≤ B := by
  by_cases only : ∀ x ∈ L, x ∈ heads B R
  · have le := size_le nodup only
    rw [heads_length] at le
    have := (dimensions lo hi).2.2.1
    omega
  obtain ⟨x,out⟩ := Classical.not_forall.mp only
  obtain ⟨mem,absent⟩ := Classical.not_imp.mp out
  obtain ⟨w,seen,fee,eq,_⟩ := (ok.all_seats lo hi opt (pts x mem)).resolve_left absent
  have fixed : w.price r = (peak r).score := by
    apply Classical.byContradiction
    intro missed
    have cap := ok.capacity_bound lo hi opt nodup pts
    have low := ok.rare lo hi seen missed
    rw [eq] at cap
    omega
  exact ⟨eq.trans fixed,by have := (ok.origin lo hi seen fixed).1; omega⟩

theorem Limits.at_least {d h r B R n} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (crowd : Crowd B R r n) (many : (peak r).count ≤ n) :
    n = (peak r).count ∧ inRange B R r := by
  obtain ⟨v,opt,L,nodup,rfl,pts⟩ := crowd
  obtain ⟨rfl,cheap⟩ := ok.big lo hi opt nodup pts many
  have tight := ok.tight lo hi opt
  have room : (peak r).R₁ ≤ R := by
    apply Nat.le_of_not_gt
    intro small
    have sub (x) (mem : x ∈ L) :
        x ∈ (List.range ((peak r).count-1)).map (line r) := by
      obtain ⟨j,eq,_,lt⟩ := ok.line_member lo hi cheap opt (pts x mem)
      exact List.mem_map.mpr ⟨j,List.mem_range.mpr (lt small),eq.symm⟩
    have le := size_le nodup sub
    rw [List.length_map,List.length_range] at le
    have := (dimensions lo hi).2.2.1
    omega
  have zone : inRange B R r := ⟨cheap,tight.2 room,room,tight.1 cheap⟩
  have le := size_le nodup (M:=recordList r) (fun x mem =>
    (ok.recorded lo hi zone x).mpr (pts x mem))
  rw [record_size] at le
  exact ⟨Nat.le_antisymm le many,zone⟩

theorem Limits.ceiling {d h r B R n} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10)
    (crowd : Crowd B R r n) : n ≤ (peak r).count := by
  rcases Nat.le_total n (peak r).count with le|ge
  · exact le
  · exact Nat.le_of_eq (ok.at_least lo hi crowd ge).1

theorem Limits.record_cases {d h r B R} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10) :
    Crowd B R r (peak r).count ↔ inRange B R r := by
  constructor
  · intro pack
    exact (ok.at_least lo hi pack (Nat.le_refl _)).2
  · intro zone
    exact ⟨_,ok.hits lo hi zone,recordList r,distinct r,record_size r,
      fun x mem => (ok.recorded lo hi zone x).mp mem⟩

theorem Limits.attain {d h r} (ok : Limits d h) (lo : 6 ≤ r) (hi : r ≤ 10) :
    Crowd (peak r).B₁ (peak r).R₁ r (peak r).count := by
  obtain ⟨b,t,_⟩ := dimensions lo hi
  exact (ok.record_cases lo hi).mpr ⟨Nat.le_refl _,b,Nat.le_refl _,t⟩

end Langton.Exclusion.Radius.Joint.Corner.Ties
