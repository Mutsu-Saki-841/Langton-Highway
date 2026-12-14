import NineScoreCache

/-! Enumerate assignments as bits of one unbounded natural number. -/
namespace Langton.Nine.Elim
set_option maxRecDepth 50000
set_option maxHeartbeats 100000000
set_option exponentiation.threshold 2048

def bitsOf (n : Nat) (q : Point) : Bool := n.testBit (ix q)

def binary (test : Nat → Bool) : List Point → Nat → Bool
  | [], n => test n
  | p::ps, n => binary test ps n && binary test ps (n ^^^ (1 <<< ix p))

theorem binary_witness (test : Nat → Bool) (u : List Point) (n : Nat) (C : Tape)
    (gr : u.all grid = true) (yes : binary test u n = true) :
    ∃ t, test t = true ∧
      ∀ q, grid q = true → bitsOf t q = if q ∈ u then C q else bitsOf n q := by
  induction u generalizing n with
  | nil => exact ⟨n,yes,by simp⟩
  | cons p ps ih =>
    obtain ⟨gp,gps⟩ := Bool.and_eq_true _ _ |>.mp gr
    obtain ⟨without,withBit⟩ := Bool.and_eq_true _ _ |>.mp yes
    by_cases same : bitsOf n p = C p
    · obtain ⟨t,ht,r⟩ := ih n gps without
      refine ⟨t,ht,fun q gq => ?_⟩
      rw [r _ gq]
      by_cases e : q = p
      · subst q; simp [same]
      · simp [e]
    · obtain ⟨t,ht,r⟩ := ih _ gps withBit
      refine ⟨t,ht,fun q gq => ?_⟩
      rw [r _ gq]
      by_cases e : q = p
      · subst q
        have rev : bitsOf (n ^^^ (1 <<< ix p)) p = C p := by
          unfold bitsOf at *
          simp only [Nat.testBit_xor,Nat.one_shiftLeft,Nat.testBit_two_pow]
          cases h₁ : n.testBit (ix p) <;> cases h₂ : C p <;> simp_all
        simp [rev]
      · have neq : ix p ≠ ix q := fun t => e ((grid_inj p q gp gq).mp t).symm
        simp [bitsOf,Nat.testBit_xor,Nat.one_shiftLeft,e,neq]

def localLE (ls : List Factor) (out : Factor) : Bool :=
  let u := scope (out::ls)
  u.all grid && binary (fun n => decide (total ls (bitsOf n) ≤ out.get (bitsOf n))) u 0

theorem localLE_sound (ls : List Factor) (out : Factor)
    (yes : localLE ls out = true) (C : Tape) : total ls C ≤ out.get C := by
  have ok := Bool.and_eq_true _ _ |>.mp yes
  obtain ⟨n,t,h⟩ := binary_witness
    (fun n => decide (total ls (bitsOf n) ≤ out.get (bitsOf n))) (scope (out::ls)) 0 C ok.1 ok.2
  have ag : Agree (scope (out::ls)) (bitsOf n) C :=
    fun q hq => by rw [h _ (List.all_eq_true.mp ok.1 _ hq),if_pos hq]
  have a : Agree out.vars (bitsOf n) C := fun q hq => ag q <| List.mem_eraseDups.mpr <|
    List.mem_flatMap.mpr ⟨out,by simp,hq⟩
  have b : Agree (scope ls) (bitsOf n) C := by
    intro q hq
    obtain ⟨e,he,hv⟩ := List.mem_flatMap.mp (List.mem_eraseDups.mp hq)
    exact ag q (List.mem_eraseDups.mpr (List.mem_flatMap.mpr ⟨e,by simp [he],hv⟩))
  have r := of_decide_eq_true t
  rw [total_on ls _ C b,out.valid _ C a] at r
  exact r

def cert (limit : Int) : List Message → List Factor → Bool
  | [], l => localLE l (constant limit)
  | m::ms, l =>
    let pair := l.partition (fun e => e.vars.contains m.cell)
    let out := packed m.vars m.code
    localLE pair.1 out && cert limit ms (out::pair.2)

theorem cert_sound (limit : Int) (ms : List Message) (l : List Factor)
    (h : cert limit ms l = true) (B : Tape) : total l B ≤ limit := by
  induction ms generalizing l with
  | nil => exact localLE_sound l (constant limit) h B
  | cons m ms ih =>
    let pair := l.partition (fun e => e.vars.contains m.cell)
    let out := packed m.vars m.code
    have tests : localLE pair.1 out = true ∧ cert limit ms (out::pair.2) = true :=
      Bool.and_eq_true _ _ |>.mp h
    have bound := localLE_sound _ _ tests.1 B
    have next := ih _ tests.2
    change total (out::pair.2) B ≤ limit at next
    simp only [total,List.map_cons,List.sum_cons] at next
    have split : total l B = total pair.1 B + total pair.2 B :=
      total_split l B (fun e => e.vars.contains m.cell)
    unfold total at *
    omega

end Langton.Nine.Elim
