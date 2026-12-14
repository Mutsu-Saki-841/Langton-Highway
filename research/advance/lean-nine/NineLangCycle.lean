import NineLangRules

/-! A return of length 61 which has four predecessors has E,C,A
immediately before it. Infinitely many such returns therefore give
a full standard tail, at phase 68 when read from the first marker. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

theorem memAlpha (x : Token) : x ∈ alphabet := by cases x <;> simp [alphabet]

theorem tokenEq (x y : Token) : (x==y) = true ↔ x=y := by
  cases x <;> cases y <;> decide

theorem locks (x : Token) :
    (((x = .a ∨ survived [x,.e] = false) ∨
       ∀ y, y ∈ alphabet → survived [x,.e,y] = false) ∧
    (x = .c ∨ survived [x,.a,.e] = false)) ∧
    ((x = .d ∨ x = .e) ∨ survived [x,.c,.a,.e] = false) ∧
    survived [x,.d,.c,.a,.e] = false := by
  have cert := List.all_eq_true.mp checkE _ (memAlpha x)
  simp only [beforeE,Bool.and_eq_true,Bool.or_eq_true,List.all_eq_true,
             Bool.not_eq_true',tokenEq] at cert
  exact ⟨cert.1.1,cert.1.2,cert.2⟩

theorem Carries.notDenied {xs : List Token} (a : Carries xs) : survived xs ≠ false := by
  rw [a.passes]; decide

theorem predecessor {w x y z v : Token} (p : Carries [z,.e])
    (q : Carries [z,.e,v]) (r : Carries [y,z,.e]) (t : Carries [x,y,z,.e])
    (u : Carries [w,x,y,z,.e]) : x=.e ∧ y=.c ∧ z=.a := by
  have za := ((locks z).1.1.resolve_right
    (fun all => q.notDenied (all v (memAlpha v)))).resolve_right p.notDenied
  subst z
  have yc := (locks y).1.2.resolve_right r.notDenied
  subst y
  have xe := (locks x).2.1.resolve_right t.notDenied
  rcases xe with rfl|rfl
  · exact False.elim (u.notDenied (locks w).2.2)
  · exact ⟨rfl,rfl,rfl⟩

theorem Chain.prior (c : Chain) (i : Nat) (hit : c.name (i+4)=.e) :
    c.name (i+1)=.e ∧ c.name (i+2)=.c ∧ c.name (i+3)=.a := by
  have p := c.two (i+3)
  have q := c.triple (i+3)
  have r := c.triple (i+2)
  have t := c.four (i+1)
  have u := c.five i
  rw [hit] at p q r t u
  exact predecessor p q r t u

def Often (c : Chain) : Prop := ∀ n, ∃ i, n ≤ i ∧ c.name i = .e

theorem Chain.between (c : Chain) (i : Nat) (hi : 4 ≤ i) (first : c.name i = .e)
    (j : Nat) (later : i < j) (hit : c.name j = .e) :
    c.name (i+1) = .c ∧ c.name (i+2) = .a ∧ c.name (i+3) = .e := by
  induction j using Nat.strongRecOn with
  | ind j ih =>
    have prev := c.prior (j-4) (by rwa [show j-4+4=j by omega])
    obtain ⟨earlier,mid,last⟩ := prev
    by_cases far : i < j-4+1
    · exact ih _ (by omega) far earlier
    · have eq : i=j-4+1 ∨ i=j-4+2 ∨ i=j-4+3 := by omega
      rcases eq with eq|eq|eq
      · rw [show j-4+2=i+1 by omega] at mid
        rw [show j-4+3=i+2 by omega] at last
        rw [show j=i+3 by omega] at hit
        exact ⟨mid,last,hit⟩
      · rw [← eq,first] at mid
        contradiction
      · rw [← eq,first] at last
        contradiction

theorem Often.next {c : Chain} (many : Often c) (i : Nat) (hi : 4 ≤ i)
    (first : c.name i = .e) :
    c.name (i+1) = .c ∧ c.name (i+2) = .a ∧ c.name (i+3) = .e := by
  obtain ⟨j,later,hit⟩ := many (i+1)
  exact c.between i hi first j later hit

theorem Often.standard {c : Chain} (many : Often c) (i : Nat) (hi : 4 ≤ i)
    (first : c.name i = .e) : Recurs (c.site i) 68 := by
  intro n
  induction n using Nat.strongRecOn generalizing i with
  | ind n ih =>
    obtain ⟨one,two,three⟩ := many.next i hi first
    by_cases small : n < 104
    · have w := takeBlock (c.three i) 104
      rw [first,one,two,show (mark++tok .e++tok .c++tok .a).take 104 =
        stdWord 68 104 by decide,Block,stdLen,see_std] at w
      exact w n small
    · have jump : c.site (i+3) = run 104 (c.site i) := by
        rw [c.jump,c.jump,c.jump,← run_split,← run_split,first,one,two]
        rfl
      have rest := ih (n-104) (by omega) (i+3) (by omega) three
      rw [jump,← read_split,show 104+(n-104)=n by omega] at rest
      rw [rest,show 68+n=(68+(n-104))+104 by omega,letter_period]

theorem Often.entry {c : Chain} (many : Often c) : ∃ e, StandardAt (c.site 0) e := by
  obtain ⟨i,hi,w⟩ := many 4
  obtain ⟨j,whereAt⟩ := c.reach i
  exact ⟨j,68,by decide,whereAt ▸ many.standard i hi w⟩

#print axioms Often.entry
end Langton.Nine
