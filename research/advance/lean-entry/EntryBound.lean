import EntryBack

/-! All real traces with a prescribed first standard time reach a stopping
node. The well-founded measure is the number of bits left before the spine,
not the length of the growing periodic part. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

variable {s : State} {m e : Nat}

def StopResult (s : State) (e : Nat) : Prop :=
  atStart s 12 ∧ ∀ m, Mass s m → Limit s m e

theorem goBack (legal : Nine s) (k : Kind) (n : Nat)
    (compat : k.compatible n) (f : Frame) (fuel i : Nat) (r : Cursor)
    (h : Live (run i s) k n f r) (test : check k fuel r = true)
    (first : ∀ j, i=j+1 → r.front=[] → k.locked = true → black (run j s) = true) :
    StopResult s (i+r.front.length+24*n) ∨
      ∃ j, j+24=i+r.front.length ∧ Spine (run j s) k.east (n+1) := by
  induction fuel generalizing i r with
  | zero =>
    let u := r.front.take (r.front.length-24)
    have eq : u ++ tile k.east = r.front := beq_iff_eq.mp test
    have len := congrArg List.length eq
    rw [List.length_append,tileLength] at len
    have word := h.word
    rw [← eq,List.append_assoc] at word
    refine .inr ⟨i+u.length,by omega,?_⟩
    rw [run_split]
    exact ((completeAppend _ _ _ _).mp word).2
  | succ fuel ih =>
    cases i with
    | zero =>
      rw [Nat.zero_add]
      exact .inl ⟨h.local12 (stopping test),fun _ mass => h.stop mass compat (stopping test)⟩
    | succ i =>
      rw [run_last] at h
      have allowed := h.allowed (legal i) (first i rfl)
      obtain ⟨small,next⟩ := passing test allowed
      have earlier := ih i _ (h.previous small) next (by
        intro j _ impossible
        contradiction)
      rw [show i.succ+r.front.length=i+(r.before (black (run i s))).front.length by
        simp [Cursor.before]; omega]
      exact earlier

theorem rootChoice (b : Bool) (n : Nat) :
    ∃ k : Kind, k.east=b ∧ k.compatible n := by
  cases b with
  | true => exact ⟨.d,rfl,True.intro⟩
  | false =>
    cases n with
    | zero => exact ⟨.z,rfl,rfl⟩
    | succ n => exact ⟨.a,rfl,show 1 ≤ n+1 by omega⟩

theorem beforeWhite (t : State)
    (h : (step t).tape ((Frame.current (step t)).place (0,-1)) = false) :
    black t = true := by
  have pos : t.head.pos = (Frame.current (step t)).place (0,-1) :=
    (prevPose (startPose (step t))).pos
  rw [← pos] at h
  change flip t.head.pos t.tape t.head.pos = false at h
  simpa [flip,black] using h

theorem oneLayer (legal : Nine s)
    (prev : ∀ j, e=j+1 → black (run j s) = true)
    (b : Bool) (i n : Nat) (length : e=i+24*n) (spine : Spine (run i s) b n) :
    StopResult s e ∨ ∃ j, j+24=i ∧ Spine (run j s) b (n+1) := by
  obtain ⟨k,rfl,compat⟩ := rootChoice b n
  obtain ⟨fits,bulk,one⟩ := prepare _ _ _ compat spine
  have live : Live (run i s) k n (Frame.current (run i s)) (root k) :=
    ⟨startPose _,fits,rootLow _,bulk,spine⟩
  rw [length]
  apply goBack legal k n compat _ k.depth i (root k) live (checked k)
  intro j ij _ lock
  rcases one lock with initial|white
  · apply prev; omega
  · rw [ij,run_last] at white
    exact beforeWhite _ white

theorem sweep (legal : Nine s)
    (prev : ∀ j, e=j+1 → black (run j s) = true)
    (b : Bool) (i n : Nat) (length : e=i+24*n) (spine : Spine (run i s) b n) :
    StopResult s e := by
  induction i using Nat.strongRecOn generalizing n with
  | ind i ih =>
    rcases oneLayer legal prev b i n length spine with done|⟨j,cut,next⟩
    · exact done
    · exact ih j (by omega) (n+1) (by omega) next

theorem stopResult (legal : Nine s) (entry : Exact s e) : StopResult s e := by
  obtain ⟨⟨p,hp,std⟩,minimal⟩ := entry
  cases e with
  | zero =>
    refine ⟨⟨p,hp,fun i _ => std i⟩,?_⟩
    intro m mass
    have lower := massStandard hp std mass
    refine ⟨lower,Nat.zero_le _,?_⟩
    unfold latest
    split <;> omega
  | succ i =>
    rw [run_last] at std
    have notYet : ¬ StandardAt (run i s) 0 := by
      intro h
      exact minimal i (by omega) h
    obtain ⟨phase,bit⟩ := terminalCases _ p hp std notYet (legal i)
    have prev : ∀ j, i.succ=j+1 → black (run j s) = true := by
      intro j ij
      rwa [show j=i by omega]
    rw [← run_last] at std
    rcases phase with rfl|rfl
    · exact sweep legal prev false (i+1) 0 rfl ((completeNil _ _).mpr std)
    · exact sweep legal prev true (i+1) 0 rfl ((completeNil _ _).mpr std)

theorem firstTime (has : ∃ i, StandardAt s i) : ∃ e, Exact s e := by
  obtain ⟨i,h⟩ := has
  induction i using Nat.strongRecOn with
  | ind i ih =>
    by_cases before : ∃ k, k < i ∧ StandardAt s k
    · obtain ⟨j,lt,hj⟩ := before
      exact ih j lt hj
    · exact ⟨i,h,fun j lt t => before ⟨j,lt,t⟩⟩

/-- The upper bound including the equality word. Exact includes the
existence of a permanent standard suffix as well as the first-time test. -/
theorem upper (mass : Mass s m) (legal : Nine s) (entry : Exact s e) : Limit s m e :=
  (stopResult legal entry).2 _ mass

theorem continueAt (a : StandardAt s e) (i : Nat) : StandardAt (run i s) e := by
  obtain ⟨p,_,standard⟩ := a
  refine ⟨(p+i)%104,by omega,?_⟩
  intro j
  rw [← run_split,Nat.add_comm i e,run_split,← read_split,standard,modLetter,Nat.add_assoc]

/-- The local upgrade needs eventual standardity but no finiteness of ink. -/
theorem extend (legal : Nine s) (has : ∃ e, StandardAt s e) : Twelve s := by
  intro i
  obtain ⟨n,w⟩ := has
  obtain ⟨_,first⟩ := firstTime ⟨n,continueAt w i⟩
  have tail : Nine (run i s) := by
    intro j
    rw [← run_split]
    exact legal _
  exact (stopResult tail first).1

theorem conditionalUpper (mass : Mass s m) (legal : Nine s)
    (has : ∃ i, StandardAt s i) : ∃ e, Exact s e ∧ Limit s m e := by
  obtain ⟨e,h⟩ := firstTime has
  exact ⟨e,h,upper mass legal h⟩

#print axioms extend
#print axioms upper
#print axioms conditionalUpper
end Langton.Entry
