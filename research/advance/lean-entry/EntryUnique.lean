import EntryBound

/-! Equality of the word forces equality of the entire optimal tape.
If two optimal tapes differed, removing just one black site on which
they differ would preserve all readings and contradict strict increase. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

def Maximizer (s : State) (m : Nat) : Prop :=
  Mass s m ∧ Nine s ∧ Exact s (latest m)

variable {s t : State} {m e : Nat}

theorem Nine.transfer (h : Nine s) (eq : reads s = reads t) : Nine t := by
  intro i
  obtain ⟨p,hp,w⟩ := h i
  refine ⟨p,hp,?_⟩
  intro j hj
  rw [← read_split,← eq,read_split]
  exact w j hj

theorem StandardAt.transfer (h : StandardAt s e) (eq : reads s = reads t) : StandardAt t e := by
  obtain ⟨p,hp,w⟩ := h
  refine ⟨p,hp,?_⟩
  intro i
  rw [← read_split,← eq,read_split]
  exact w i

theorem Exact.transfer (h : Exact s e) (eq : reads s = reads t) : Exact t e :=
  ⟨h.1.transfer eq,fun i hi a => h.2 i hi (a.transfer eq.symm)⟩

theorem Peak.same (a : Peak s m) (b : Peak t m) : reads s = reads t := by
  obtain ⟨i,_,⟨mi,p⟩|⟨mi,p⟩⟩ := a <;> obtain ⟨j,_,⟨mj,q⟩|⟨mj,q⟩⟩ := b
  · rw [show j=i by omega] at q
    exact p.same q
  · omega
  · omega
  · rw [show j=i by omega] at q
    exact p.same q

theorem Maximizer.pattern (h : Maximizer s m) : Peak s m :=
  (upper h.1 h.2.1 h.2.2).2.2 rfl

/-- A third tape need only copy the two witnesses at their agreement sites. -/
theorem shared (s t r : State) (hs : s.head = t.head) (hr : s.head = r.head)
    (w : reads s = reads t)
    (agree : ∀ q, s.tape q = t.tape q → r.tape q = s.tape q) :
    reads s = reads r := by
  funext i
  induction i generalizing s t r with
  | zero =>
    have b : bit s = bit t := congrFun w 0
    have c : black s = black t := by rw [← bit_black,← bit_black,b]
    unfold black at c
    rw [← hs] at c
    change bit s = bit r
    rw [bit,bit,black,black,← hr,agree _ c]
  | succ i ih =>
    have b : bit s = bit t := congrFun w 0
    have c : black s = black t := by rw [← bit_black,← bit_black,b]
    have y : s.tape s.head.pos = t.tape s.head.pos := by simpa only [black,← hs] using c
    have z : black r = black s := by simpa only [black,← hr] using agree _ y
    rw [read_next,read_next]
    apply ih (step s) (step t) (step r)
    · simp only [step,hs,c]
    · simp only [step,hr,z]
    · funext j
      exact congrFun w (j+1)
    · intro q equal
      by_cases pos : q = s.head.pos
      · simp only [step,flip,← hr,pos,agree _ y]
      · have eq : s.tape q = t.tape q := by
          simpa only [step,flip,← hs,if_neg pos] using equal
        simp only [step,flip,← hr,if_neg pos,agree q eq]

def clear (s : State) (q : Point) : State :=
  ⟨s.head,fun p => if p = q then false else s.tape p⟩

theorem Mass.clear (h : Mass s m) (q : Point) (ink : s.tape q = true) :
    Mass (Entry.clear s q) (m-1) := by
  obtain ⟨a,dis,len,all⟩ := h
  have mem := (all q).mp ink
  refine ⟨a.erase q,dis.erase _,by rw [List.length_erase_of_mem mem,len],?_⟩
  intro p
  by_cases eq : p=q
  · subst p
    simp [Entry.clear,dis.not_mem_erase]
  · simp only [Entry.clear,if_neg eq,List.mem_erase_of_ne eq,all]

theorem contained (a : Maximizer s m) (b : Maximizer t m) (same : s.head = t.head)
    (q : Point) (blackq : s.tape q = true) : t.tape q = true := by
  apply Classical.byContradiction
  intro miss
  have eq : reads s = reads (clear s q) := by
    apply shared s t (clear s q) same rfl (a.pattern.same b.pattern)
    intro p both
    have ne : p ≠ q := by
      intro e
      subst p
      exact miss (both.symm.trans blackq)
    exact if_neg ne
  have small := upper (a.1.clear q blackq) (a.2.1.transfer eq) (a.2.2.transfer eq)
  have impossible := latestStrict small.1 (show m-1<m by have := small.1; omega)
  exact (Nat.not_lt_of_ge small.2.1) impossible

theorem uniqueTape (a : Maximizer s m) (b : Maximizer t m) (same : s.head = t.head) :
    s.tape = t.tape := by
  funext q
  have ab := contained a b same q
  have ba := contained b a same.symm q
  cases x : s.tape q <;> cases y : t.tape q <;> simp_all

#print axioms uniqueTape
end Langton.Entry
