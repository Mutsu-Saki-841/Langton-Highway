import NineScoreBase

/-! Exact elimination of shared Boolean cells. Each replacement message is
checked on the union of its scope and the input scopes. -/
namespace Langton.Nine.Elim
set_option maxRecDepth 50000
set_option maxHeartbeats 100000000

def Agree (u : List Point) (B C : Tape) : Prop := ∀ p, p ∈ u → B p = C p

structure Factor where
  vars : List Point
  get : Tape → Int
  valid : ∀ B C, Agree vars B C → get B = get C

def total (l : List Factor) (B : Tape) : Int := (l.map fun e => e.get B).sum

def scope (l : List Factor) : List Point := (l.flatMap Factor.vars).eraseDups

theorem total_on (l : List Factor) (B C : Tape) (h : Agree (scope l) B C) :
    total l B = total l C := by
  unfold total
  congr 1
  apply List.map_congr_left
  intro e he
  exact e.valid B C (fun p hp => h p <| List.mem_eraseDups.mpr <|
    List.mem_flatMap.mpr ⟨e,he,hp⟩)

theorem total_split (l : List Factor) (B : Tape) (p : Factor → Bool) :
    total l B = total (l.partition p).1 B + total (l.partition p).2 B := by
  rw [List.partition_eq_filter_filter]
  simp only [total]
  induction l with
  | nil => simp
  | cons e l ih =>
    cases h : p e <;> simp [List.filter,h] at * <;> omega

def setBit (B : Tape) (p : Point) (b : Bool) : Tape :=
  fun q => if q = p then b else B q

def scan (test : Tape → Bool) : List Point → Tape → Bool
  | [], B => test B
  | p::ps, B => scan test ps (setBit B p false) && scan test ps (setBit B p true)

theorem scan_witness (test : Tape → Bool) (u : List Point) (B C : Tape)
    (yes : scan test u B = true) :
    ∃ D, test D = true ∧ ∀ q, D q = if q ∈ u then C q else B q := by
  induction u generalizing B with
  | nil => exact ⟨B,yes,by simp⟩
  | cons p ps ih =>
    have ok : scan test ps (setBit B p (C p)) = true := by
      obtain ⟨l,r⟩ := Bool.and_eq_true _ _ |>.mp yes
      cases C p
      · exact l
      · exact r
    obtain ⟨D,v,h⟩ := ih _ ok
    refine ⟨D,v,fun q => ?_⟩
    rw [h]
    by_cases e : q = p
    · subst q; simp [setBit]
    · simp [setBit,e]

def checkLE (ls : List Factor) (out : Factor) : Bool :=
  scan (fun B => decide (total ls B ≤ out.get B)) (scope (out::ls)) (fun _ => false)

theorem checkLE_sound (ls : List Factor) (out : Factor)
    (yes : checkLE ls out = true) (C : Tape) : total ls C ≤ out.get C := by
  obtain ⟨D,t,h⟩ := scan_witness (fun B => decide (total ls B ≤ out.get B))
    (scope (out::ls)) (fun _ => false) C yes
  have ag : Agree (scope (out::ls)) D C := fun q hq => by rw [h,if_pos hq]
  have a : Agree out.vars D C := fun q hq => ag q <| List.mem_eraseDups.mpr <|
    List.mem_flatMap.mpr ⟨out,by simp,hq⟩
  have b : Agree (scope ls) D C := by
    intro q hq
    obtain ⟨e,he,hv⟩ := List.mem_flatMap.mp (List.mem_eraseDups.mp hq)
    exact ag q (List.mem_eraseDups.mpr (List.mem_flatMap.mpr ⟨e,by simp [he],hv⟩))
  have r := of_decide_eq_true t
  rw [total_on ls D C b,out.valid D C a] at r
  exact r

def index (B : Tape) : List Point → Nat
  | [] => 0
  | p::ps => (B p).toNat + 2*index B ps

theorem index_on (u : List Point) (B C : Tape) (h : Agree u B C) :
    index B u = index C u := by
  induction u with
  | nil => rfl
  | cons p ps ih =>
    rw [index,index,h p (by simp),ih (fun q hq => h q (by simp [hq]))]

def packed (u : List Point) (v : Nat) : Factor where
  vars := u
  get B := Int.ofNat ((v >>> (20*index B u)) % 1048576) - 524288
  valid B C h := by rw [index_on u B C h]

def constant (a : Int) : Factor := ⟨[],fun _ => a,fun _ _ _ => rfl⟩

structure Message where
  cell : Point
  vars : List Point
  code : Nat

def check (limit : Int) : List Message → List Factor → Bool
  | [], l => checkLE l (constant limit)
  | m::ms, l =>
    let pair := l.partition (fun e => e.vars.contains m.cell)
    let out := packed m.vars m.code
    checkLE pair.1 out && check limit ms (out::pair.2)

theorem check_sound (limit : Int) (ms : List Message) (l : List Factor)
    (h : check limit ms l = true) (B : Tape) : total l B ≤ limit := by
  induction ms generalizing l with
  | nil => exact checkLE_sound l (constant limit) h B
  | cons m ms ih =>
    let pair := l.partition (fun e => e.vars.contains m.cell)
    let out := packed m.vars m.code
    have tests : checkLE pair.1 out = true ∧ check limit ms (out::pair.2) = true :=
      Bool.and_eq_true _ _ |>.mp h
    have bound := checkLE_sound _ _ tests.1 B
    have next := ih _ tests.2
    change total (out::pair.2) B ≤ limit at next
    simp only [total,List.map_cons,List.sum_cons] at next
    have split : total l B = total pair.1 B + total pair.2 B :=
      total_split l B (fun e => e.vars.contains m.cell)
    unfold total at *
    omega

end Langton.Nine.Elim
