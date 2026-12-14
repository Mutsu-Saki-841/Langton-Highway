import ExWhiteSpec

/-! A second bitset replay also keeps the two arrival logs at heights
    22 and 26. Their entire ordered head triples are retained. -/

namespace Langton.Exclusion.Ledger
open White

abbrev Arrival := Nat × Nat × Nat
abbrev Frame := Snapshot × List Arrival × List Arrival

def unpackHead (e : Arrival) : Head := ⟨position e.1,e.2.1,e.2.2⟩

def onLow (v p : Nat) : Bool := decide (v < p%96 + p/96)

def notice (v p u d h : Nat) (log : List Arrival) : List Arrival :=
  if onLow v p = onLow v u then log else (u,d,h) :: log

def replay : Nat → Nat → Nat → Nat → Nat → List Arrival → List Arrival → Option Frame
  | 0,p,d,h,a,l,r => some ((p,d,h,a),l,r)
  | n+1,p,d,h,a,l,r =>
    if inside p then
      let b := a.testBit p
      let q := turn d b
      let u := move p q
      let t := remember h (if b then 1 else 0)
      replay n u q t (a ^^^ (2^p)) (notice 74 p u q t l) (notice 70 p u q t r)
    else none

def play (n : Nat) (s : Frame) :=
  replay n s.1.1 s.1.2.1 s.1.2.2.1 s.1.2.2.2 s.2.1 s.2.2

theorem low_ok (v p d h : Nat) : low (96-(v:Int)) ⟨position p,d,h⟩ = onLow v p := by
  rw [Bool.eq_iff_iff]
  simp only [low,height,position,onLow,decide_eq_true_eq]
  omega

theorem log_ok (v d h p u q t : Nat) (l : List Arrival) :
    (notice v p u q t l).map unpackHead =
      (crossing (96-(v:Int)) ⟨position p,d,h⟩ ⟨position u,q,t⟩).reverse ++ l.map unpackHead := by
  rw [crossing,low_ok,low_ok,notice]
  split <;> simp [unpackHead]

def Valid (n : Nat) (s : State) (l r : List Head) (u : Frame) : Prop :=
  run n s = unpack u.1 ∧
  (crossings 22 n s).reverse ++ l = u.2.1.map unpackHead ∧
  (crossings 26 n s).reverse ++ r = u.2.2.map unpackHead

theorem next {n : Nat} {s : State} {l r : List Head} {u : Frame}
    (ok : Valid n (step s)
      ((crossing 22 s.head (step s).head).reverse ++ l)
      ((crossing 26 s.head (step s).head).reverse ++ r) u) : Valid (n+1) s l r u := by
  simpa only [Valid,run,crossings,List.reverse_append,List.append_assoc] using ok

theorem path {n p d h a : Nat} {l r : List Arrival} {u : Frame}
    (ok : replay n p d h a l r = some u) :
    Valid n (state p d h a) (l.map unpackHead) (r.map unpackHead) u := by
  induction n generalizing p d h a l r with
  | zero =>
    rw [replay,Option.some.injEq] at ok
    subst u
    exact ⟨rfl,rfl,rfl⟩
  | succ n ih =>
    rw [replay] at ok
    split at ok
    · rename_i pos
      have later := ih ok
      apply next
      rw [White.one pos]
      simpa only [log_ok 74 d h,log_ok 70 d h,state] using later
    · contradiction

theorem split (c : Int) (n m : Nat) (s : State) :
    crossings c (n+m) s = crossings c n s ++ crossings c m (run n s) := by
  induction n generalizing s with
  | zero => simp [crossings,run]
  | succ n ih => rw [Nat.succ_add,crossings,crossings,run,ih,List.append_assoc]

def Portion (s : Frame) (n : Nat) (t : Frame) : Prop :=
  Valid n (unpack s.1) (s.2.1.map unpackHead) (s.2.2.map unpackHead) t

theorem portion {s t : Frame} {n : Nat} (ok : play n s = some t) : Portion s n t := path ok

theorem Portion.join {s t u : Frame} {n m : Nat}
    (a : Portion s n t) (b : Portion t m u) : Portion s (n+m) u := by
  unfold Portion Valid
  rw [Windows.run_split,split,split,a.1,b.1,List.reverse_append,List.reverse_append,
    List.append_assoc,List.append_assoc,a.2.1,a.2.2,b.2.1,b.2.2]
  exact ⟨rfl,rfl,rfl⟩

def mask : Shape → Nat
  | [] => 0
  | p :: s => (2 ^ key p) ||| mask s

theorem stencil (s : Shape) (h : ∀ p ∈ s, within p) (q : Site) :
    White.read (mask s) q = s.contains q := by
  induction s with
  | nil => simp [mask,White.read]
  | cons p s ih =>
    have hp := h p List.mem_cons_self
    have rest := ih (fun x hx => h x (List.mem_cons_of_mem p hx))
    rw [List.contains_cons,←rest,mask,White.read,White.read]
    by_cases small : within q
    · have same : key p = key q ↔ p = q := by
        refine ⟨fun eq => ?_,congrArg key⟩
        rw [←back hp,←back small,eq]
      rw [if_pos small,if_pos small,Nat.testBit_or,Nat.testBit_two_pow]
      have eq : decide (key p = key q) = (q == p) := by
        rw [Bool.eq_iff_iff,decide_eq_true_eq,beq_iff_eq,same,eq_comm]
      simp [eq]
    · have ne : q ≠ p := by intro eq; exact small (eq.symm ▸ hp)
      simp [small,ne]

def initial : Frame := ((3136,0,1,mask seed1176Cells),[],[])

theorem initial_state : unpack initial.1 = seed1176 := by
  apply congrArg (State.mk origin)
  funext q
  exact stencil seed1176Cells (by decide) q

end Langton.Exclusion.Ledger
