import EntrySeed

/-! The exhibited words are legal even for length twelve. The first
standard instant is exact because the last bit of A differs from the bit
one full standard period later. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 100000000

def bridge (u v : Word) : Bool :=
  (List.range u.length).all fun i => accept12 (((u++v).drop i).take 12)

theorem bridges : bridge C A = true ∧ bridge Q A = true ∧ bridge A A = true := by decide

theorem alongBridge {s : State} {u v : Word} (w : Block s u)
    (next : see 11 (run u.length s) = v.take 11) (i : Nat) (hi : i < u.length) :
    see 12 (run i s) = ((u++v).drop i).take 12 := by
  have e := see_split s i (u.length+11-i)
  rw [Nat.add_sub_of_le (by omega),see_split s u.length 11,w,next] at e
  have d := congrArg (List.drop i) e.symm
  rw [List.drop_append,seeLen] at d
  rw [← seeTake _ 12 (u.length+11-i) (by omega)]
  have drop : see (u.length+11-i) (run i s) = (u++v.take 11).drop i := by
    have k : List.drop i (see i s) = [] := by
      exact List.drop_eq_nil_of_le (by rw [seeLen]; omega)
    simpa only [k,Nat.sub_self,List.drop_zero,List.nil_append] using d
  rw [drop,List.drop_append_of_le_length (Nat.le_of_lt hi),
      List.drop_append_of_le_length (Nat.le_of_lt hi),List.take_append,
      List.take_append (l₁:=u.drop i) (l₂:=v),List.take_take]
  rw [Nat.min_eq_left (by rw [List.length_drop]; omega)]

theorem Twelve.prepend {s : State} {u v : Word} (w : Block s u)
    (next : see 11 (run u.length s) = v.take 11)
    (test : bridge u v = true) (h : Twelve (run u.length s)) : Twelve s := by
  intro i
  by_cases small : i < u.length
  · have ok := List.all_eq_true.mp test _ (List.mem_range.mpr small)
    apply (gate12 _).mp
    rw [alongBridge w next i small]
    exact ok
  · rw [show i=u.length+(i-u.length) by omega,run_split]
    exact h _

theorem Twelve.standard {s : State} {p : Nat} (h : Recurs s p) : Twelve s := by
  intro i
  refine ⟨(p+i)%104,by omega,?_⟩
  intro j _
  rw [← read_split,h,modLetter,Nat.add_assoc]

theorem twelveA {s : State} {n : Nat} (h : Spine s false n) : Twelve s := by
  induction n generalizing s with
  | zero => exact Twelve.standard (spineZero h)
  | succ n ih =>
    obtain ⟨w,q⟩ := spineStep h
    exact Twelve.prepend w (spine11 q) bridges.2.2 (ih q)

theorem periodicAfter {s : State} {e : Nat} (h : StandardAt s e)
    (i : Nat) (hi : e ≤ i) : reads s i = reads s (i+104) := by
  obtain ⟨p,_,w⟩ := h
  rw [show i=e+(i-e) by omega,Nat.add_assoc,read_split,read_split,w,w,← Nat.add_assoc,
      letter_period]

theorem lastBit {s : State} {u : Word} (h : Complete s (u++[true]) 0) :
    Exact s (u.length+1) := by
  have atEnd : Recurs (run (u.length+1) s) 0 := by
    simpa only [List.length_append,List.length_singleton] using h.2
  have bitNow : black (run u.length s) = true :=
    ((blockCons _ _ _).mp ((completeAppend _ _ _ _).mp h).2.1).1
  have yes : reads s u.length = 1 := by simp [reads,bit,bitNow]
  have no : reads s (u.length+104) = 0 := by
    rw [show u.length+104=u.length+1+103 by omega,read_split,atEnd]
    decide
  refine ⟨⟨0,by decide,atEnd⟩,?_⟩
  intro i hi prev
  have e := periodicAfter prev u.length (by omega)
  omega

theorem exactCopies {s : State} {u : Word} {n : Nat} (hn : 1 ≤ n)
    (h : Complete s (u++copies A n) 0) : Exact s (u.length+24*n) := by
  cases n with
  | zero => contradiction
  | succ n =>
    let pre := (u++copies A n)++A.take 23
    have eq : u++copies A (n+1) = pre++[true] := by
      unfold pre
      rw [copiesEnd,List.append_assoc,show A.take 23 ++ [true] = A by decide,
          List.append_assoc]
    have len : u.length+24*(n+1) = pre.length+1 := by
      unfold pre
      rw [List.length_append,List.length_append,List.length_take,copiesLen,show A.length=24 by decide]
      omega
    rw [eq] at h
    rw [len]
    exact lastBit h

theorem Peak.results {s : State} {m : Nat} (a : Peak s m) :
    Twelve s ∧ Exact s (latest m) := by
  obtain ⟨n,hn,⟨rfl,w⟩|⟨rfl,w⟩⟩ := a
  · have g : Block s C ∧ Spine (run C.length s) false n := (completeAppend _ _ _ _).mp w
    refine ⟨Twelve.prepend g.1 (spine11 g.2) bridges.1 (twelveA g.2),?_⟩
    rw [show latest (9+2*n)=C.length+24*n by
      rw [latest,show C.length=11 by decide]; split <;> omega]
    exact exactCopies hn w
  · have g : Block s Q ∧ Spine (run Q.length s) false n := (completeAppend _ _ _ _).mp w
    refine ⟨Twelve.prepend g.1 (spine11 g.2) bridges.2.1 (twelveA g.2),?_⟩
    rw [show latest (10+2*n)=Q.length+24*n by
      rw [latest,show Q.length=14 by decide]; split <;> omega]
    exact exactCopies hn w

theorem attained (m : Nat) (h : 11 ≤ m) :
    Maximizer (seed m) m ∧ Twelve (seed m) := by
  obtain ⟨mass,pattern⟩ := seedPattern m h
  obtain ⟨legal,entry⟩ := pattern.results
  exact ⟨⟨mass,fun i => shorter (legal i) (by decide),entry⟩,legal⟩

#print axioms attained
end Langton.Entry
