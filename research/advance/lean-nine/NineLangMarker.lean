import NineLangGraph

/-! If no marker occurs, minimize the rank of a suffix occurring on
the real trace. Every subsequent step preserves this minimum and
emits the next bit of the 24-step axial sequence. -/
namespace Langton.Nine
open Windows Entry
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

abbrev suffix (q : Index) := (node q).suffix
abbrev level (q : Index) := (node q).rank
abbrev phase (q : Index) := (node q).phase

def Seen (s : State) (q : Index) : Prop := ∃ i, Block (run i s) (suffix q)

def Lowest (s : State) (q : Index) : Prop := ∀ t, Seen s t → level q ≤ level t

def Avoid (s : State) : Prop := ∀ i, ¬Block (run i s) mark

variable {s : State} {q : Index} {i : Nat}

theorem firstNode (h : Entry.Nine s) : ∃ q, Seen s q := by
  obtain ⟨p,hp,ok⟩ := h 0
  obtain ⟨le,w⟩ := seedNodes ⟨p,hp⟩
  refine ⟨⟨_,le⟩,0,?_⟩
  change Block (run 0 s) (node (seedIndex p)).suffix
  rw [w,Block,stdLen,see_std]
  exact fun j hj => ok j (by omega)

theorem nodeMove (leg : Entry.Nine s) (miss : Avoid s)
    (small : Lowest s q) (here : Block (run i s) (suffix q)) :
    ∃ t j, Lowest s t ∧ Block (run j s) (suffix t) ∧
      j+(suffix t).length = i+(suffix q).length+1 ∧
      black (run (i+(suffix q).length) s) = driftBit (phase q) ∧
      phase t = (phase q+1)%24 := by
  let b := black (run (suffix q).length (run i s))
  let w := suffix q ++ [b]
  have actual : Block (run i s) w := appendRead here
  have cert := validNodes q b
  let j := (node q).next b
  unfold Node.valid at cert
  dsimp only at cert
  by_cases live : j < 111
  · rw [if_pos live] at cert
    let t : Index := ⟨j,live⟩
    let k := w.length-(suffix t).length
    have eq : w.drop k = suffix t := cert.1
    have cut : Block (run (i+k) s) (suffix t) := by
      rw [run_split,← eq]
      exact dropBlock actual k
    have lower := small t ⟨i+k,cut⟩
    have same : level t = level q ∧ b = driftBit (phase q) ∧
        phase t = (phase q+1)%24 :=
      cert.2.resolve_left (Nat.not_lt_of_ge lower)
    refine ⟨t,i+k,?_,cut,?_,?_,same.2.2⟩
    · intro v seen
      rw [same.1]
      exact small v seen
    · have a := congrArg List.length eq
      rw [List.length_drop] at a
      have bound : k ≤ w.length := Nat.sub_le _ _
      have len : w.length=(suffix q).length+1 := by simp [w]
      omega
    · rw [run_split]
      exact same.2.1
  · rw [if_neg live] at cert
    rcases cert with ⟨le,no⟩|marker|no|no
    · exact False.elim (Bool.noConfusion ((lastGate actual (tailNine leg i) le).symm.trans no))
    · apply False.elim (miss (i+(w.length-8)) _)
      rw [run_split,← marker]
      exact dropBlock actual _
    · exact False.elim (Bool.noConfusion ((noClash actual _).symm.trans no))
    · exact False.elim (Bool.noConfusion ((noClash actual _).symm.trans no))

theorem lowReads (leg : Entry.Nine s) (miss : Avoid s)
    (small : Lowest s q) (here : Block (run i s) (suffix q)) (n : Nat) :
    black (run (i+(suffix q).length+n) s) = driftBit (phase q+n) := by
  induction n generalizing q i with
  | zero =>
    obtain ⟨_,_,_,_,_,bit,_⟩ := nodeMove leg miss small here
    exact bit
  | succ n ih =>
    obtain ⟨t,j,next,cut,eq,_,jump⟩ := nodeMove leg miss small here
    have a := ih next cut
    rw [eq,jump] at a
    rw [show i+(suffix q).length+(n+1)=i+(suffix q).length+1+n by omega,a]
    unfold driftBit
    rw [show ((phase q+1)%24+n)%24=(phase q+(n+1))%24 by omega]

def Axial (s : State) : Prop := ∀ n, black (run n s) = driftBit n

theorem avoidAxial (leg : Entry.Nine s) (miss : Avoid s) : ∃ j, Axial (run j s) := by
  obtain ⟨q,⟨i,here⟩,small⟩ := minimum level (firstNode leg)
  let k := 24 - phase q%24
  refine ⟨i+(suffix q).length+k,?_⟩
  intro n
  rw [← run_split,Nat.add_assoc,lowReads leg miss small here]
  unfold driftBit
  rw [show (phase q+(k+n))%24=n%24 by unfold k; omega]

#print axioms avoidAxial
end Langton.Nine
