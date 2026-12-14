import NineLangParse

/-! Soundness of the two finite searches. Every marker with eleven
earlier readings starts a full return word. Its successor has the same
amount of prior history available. -/
namespace Langton.Nine
open Windows Entry
set_option maxRecDepth 50000
set_option maxHeartbeats 80000000

variable {s : State} {h u : Word} {n : Nat}

theorem acceptSound (a : Block s (h++u)) (ok : accepted u = true) :
    ∃ x, Block s (h++tok x) := by
  obtain ⟨x,_,eq⟩ := List.any_eq_true.mp ok
  exact ⟨x,by rwa [← beq_iff_eq.mp eq]⟩

theorem mayGrow (a : Block s (h++u)) (leg : Entry.Nine s) (le : 9 ≤ h.length) :
    forwardOK h u = true := by
  have pass := lastGate a leg (by rw [List.length_append]; omega)
  rw [forwardOK,pass]
  split <;> simp [noClash a]

theorem nextGrow {b : Bool} (cert : grow h (n+1) u = true) (neg : accepted u ≠ true)
    (pass : forwardOK h (u++[b]) = true) : grow h n (u++[b]) = true := by
  have no := Bool.eq_false_iff.mpr neg
  rw [grow,no,Bool.false_or,Bool.and_eq_true] at cert
  cases b with
  | false => simpa [pass] using cert.1
  | true => simpa [pass] using cert.2

theorem growSound (leg : Entry.Nine s) (le : 9 ≤ h.length)
    (a : Block s (h++u)) (cert : grow h n u = true) :
    ∃ x, Block s (h++tok x) := by
  induction n generalizing u with
  | zero => exact acceptSound a cert
  | succ n ih =>
    by_cases yes : accepted u = true
    · exact acceptSound a yes
    · have longer := appendRead a
      rw [List.append_assoc] at longer
      exact ih longer (nextGrow cert yes (mayGrow longer leg le))

theorem nextBack {b : Bool} (cert : back (n+1) u = true)
    (pass : backwardOK (b::u) = true) : back n (b::u) = true := by
  rw [back,Bool.and_eq_true] at cert
  cases b with
  | false => simpa [pass] using cert.1
  | true => simpa [pass] using cert.2

theorem backSound (leg : Entry.Nine s) (i : Nat) (len : i+h.length=11)
    (now : Block (run i s) (h++mark)) (cert : back i (h++mark) = true) :
    ∃ x, Block (run 11 s) (mark++tok x) := by
  induction i generalizing h with
  | zero =>
    rw [Nat.zero_add] at len
    have width : 9 ≤ (h++mark).length := by rw [List.length_append]; omega
    have start : Block s ((h++mark)++[]) := by rw [List.append_nil]; exact now
    obtain ⟨x,later⟩ := growSound leg width start (show grow (h++mark) 61 [] = true from cert)
    rw [List.append_assoc] at later
    refine ⟨x,?_⟩
    rw [← len]
    exact ((blockAppend _ _ _).mp later).2
  | succ i ih =>
    let b := black (run i s)
    rw [run_last] at now
    have earlier : Block (run i s) (b::(h++mark)) :=
      (blockCons _ _ _).mpr ⟨rfl,now⟩
    have allow : backwardOK (b::(h++mark)) = true := by
      have test := firstGate earlier (tailNine leg i) (by
        rw [List.length_cons,List.length_append,show mark.length=8 by decide]; omega)
      rw [backwardOK,test,noClash earlier]; rfl
    exact ih (h:=b::h) (by rw [List.length_cons]; omega) earlier (nextBack cert allow)

theorem hasReturn (leg : Entry.Nine s) (now : Block (run 11 s) mark) :
    ∃ x, Block (run 11 s) (mark++tok x) :=
  backSound (h:=[]) leg 11 rfl now allReturns

theorem nextMark {x : Token} (a : Block s (mark++tok x)) :
    Block (run (tok x).length s) mark := by
  have d := dropBlock a (tok x).length
  rwa [tokenEnds] at d

#print axioms hasReturn
end Langton.Nine
