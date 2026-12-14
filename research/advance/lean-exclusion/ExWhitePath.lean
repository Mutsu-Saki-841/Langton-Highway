import ExWhiteCheck

/-! Coverage and displacement of the blank path after the checked prefix. -/

namespace Langton.Exclusion.White

theorem ready : Ready (run 9977 allWhite) := by
  rw [checked.1]
  exact finish_ready

theorem reads (i : Nat) : bit (run (9977+i) allWhite) = letter i := by
  rw [Windows.run_split]
  exact Guide.forever ready i

theorem milestones (n : Nat) :
    Ready (run (9977+104*n) allWhite) ∧
    (run (9977+104*n) allWhite).head.pos = (-15-2*(n:Int),10-2*(n:Int)) ∧
    (run (9977+104*n) allWhite).head.dir = 3 := by
  induction n with
  | zero =>
    rw [Nat.mul_zero,Nat.add_zero,checked.1]
    exact ⟨finish_ready,by decide,by decide⟩
  | succ n ih =>
    rw [Nat.mul_succ,←Nat.add_assoc,Windows.run_split]
    refine ⟨Guide.again ih.1,?_⟩
    have a := Guide.follow ih.1 104 (by decide)
    have v := Guide.verified _ ih.1.1
    rw [a.1,a.2.1,v.2.1,v.2.2.1,ih.2.1,ih.2.2]
    change plus _ (-2,-2) = _ ∧ (3:Nat) = 3
    refine ⟨?_,rfl⟩
    apply Prod.ext <;> simp only [plus] <;> omega

theorem frame (n i : Nat) (hi : i < 104) :
    (run (9977+104*n+i) allWhite).head.pos =
      plus (-15-2*(n:Int),10-2*(n:Int)) (Guide.sample 3 i).head.pos := by
  obtain ⟨cert,pos,dir⟩ := milestones n
  rw [Windows.run_split,(Guide.follow cert i (by omega)).1,pos,dir]

theorem displacement (t : Nat) (ht : 9977 ≤ t) (j : Nat) :
    (run (t+104*j) allWhite).head.pos = later (run t allWhite).head.pos j := by
  let i := (t-9977)%104
  let n := (t-9977)/104
  have hi : i < 104 := Nat.mod_lt _ (by decide)
  have eq : t = 9977+104*n+i := by unfold n i; omega
  conv => lhs; rw [show t+104*j = 9977+104*(n+j)+i by omega,frame _ _ hi]
  conv => rhs; rw [eq,frame _ _ hi]
  apply Prod.ext <;> simp only [plus,later] <;> omega

theorem coordinates (n i : Nat) (hi : i < 104) :
    let p := (run (9977+104*n+i) allWhite).head.pos;
    -33-2*(n:Int) ≤ p.1 ∧ p.1 ≤ -14-2*(n:Int) ∧
    -12-2*(n:Int) ≤ p.2 ∧ p.2 ≤ 10-2*(n:Int) := by
  rw [frame n i hi]
  have h := ((Guide.verified 3 (by decide)).1 ⟨i,hi⟩).2
  obtain ⟨r,hr,k,offset⟩ := Guide.located_sound h
  have limits : ∀ r ∈ lanes 3, -4 ≤ r.1.1 ∧ r.1.1 ≤ 1 ∧ -8 ≤ r.1.2 ∧ r.1.2 ≤ 0 := by
    decide
  have a := limits r hr
  change (Guide.sample 3 i).head.pos = _ at offset
  rw [offset]
  simp [plus,rayPos,vx,vy]
  omega

theorem height (i : Nat) (hi : i < 104) :
    0 ≤ level (run (9977+i) allWhite).head.pos := by
  have lo := coordinates 0 i hi
  simp only [Nat.mul_zero,Nat.add_zero] at lo
  unfold level
  omega

theorem safe (t : Nat) (ht : t < horizon) : Fits (run t allWhite) := by
  by_cases early : t < 9977
  · exact checked.2 t early
  let i := (t-9977)%104
  let n := (t-9977)/104
  have hi : i < 104 := Nat.mod_lt _ (by decide)
  have eq : t = 9977+104*n+i := by unfold n i; omega
  have hn : n < 72 := by unfold horizon at ht; omega
  have lo := coordinates n i hi
  rw [eq]
  simp only [Fits,fitting,decide_eq_true_eq]
  omega

private theorem complete {x y : Int} {d n : Nat} {a : ByteArray} {acc : List Site}
    (size : a.size = width * width) (hist : Nat)
    (ok : ∀ i < n, Fits (Mark.run i (view x y d hist a))) :
    (preludePath n x y d a acc).length = acc.length+n := by
  induction n generalizing x y d a hist acc with
  | zero => rfl
  | succ n ih =>
    have current : fitting x y := ok 0 (by omega)
    have access := site_valid size current
    rw [preludePath,if_pos access]
    let b := lookup a x y
    rw [ih (by rw [size_write,size]) (storeBit hist b)]
    · rw [List.length_cons]; omega
    · intro i hi
      unfold b
      rw [step_view access]
      exact ok (i+1) (by omega)

theorem before_ne : before ≠ [] := by
  have ok (i : Nat) (hi : i < horizon) : Fits (Mark.run i (view 0 0 0 1 blankBytes)) := by
    have eq : view 0 0 0 1 blankBytes = allWhite := by rw [view,blank_view]; rfl
    rw [eq,Fits,(same_run _ _).1]
    exact safe i hi
  have size : before.length = horizon := complete (acc:=[]) blank_size 1 ok
  intro h
  rw [h] at size
  exact (by decide : ([] : List Site).length ≠ horizon) size

end Langton.Exclusion.White
