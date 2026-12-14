import ExIdentity

/-! Arbitrary integral translation steps, with a sharp parity distinction.
    The zero vector is included in the negative cases. -/

namespace Langton.Exclusion

def point (p u : Site) (i : Nat) : Site :=
  (p.1 + (i:Int)*u.1, p.2 + (i:Int)*u.2)

def diagonal (d : Nat) : Site := (-(d:Int),-(d:Int))

def Joins (s : Shape) (p u : Site) : Prop :=
  ∃ b, (s,b) ∈ special ∧ ∃ i j, point p u i = later b j

def UnboundedOn (s : Shape) (p u : Site) (r : Nat) : Prop :=
  ∀ B, ∃ i n, B < Motif.defects (seed (translates s (point p u i))) r n

def TendsOn (s : Shape) (p u : Site) (r : Nat) : Prop :=
  ∀ B, ∃ I, ∀ i ≥ I, ∃ n, B < Motif.defects (seed (translates s (point p u i))) r n

theorem TendsOn.unbounded {s : Shape} {p u : Site} {r : Nat}
    (a : TendsOn s p u r) : UnboundedOn s p u r := by
  intro B
  obtain ⟨i,high⟩ := a B
  exact ⟨i,high i (Nat.le_refl _)⟩

theorem Coverage.stationary (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    (p : Site) (r : Nat) : ¬ UnboundedOn s p (0,0) r := by
  obtain ⟨e,ok⟩ := (h.placed mem p).1
  obtain ⟨b,low⟩ := finite_of_standard ok r
  intro high
  obtain ⟨i,n,large⟩ := high b
  rw [show point p (0,0) i = p by simp [point]] at large
  exact Nat.not_lt_of_le (low n) large

private theorem unique_base {s : Shape} {b c : Site}
    (first : (s,b) ∈ special) (second : (s,c) ∈ special) : b = c :=
  congrArg Prod.snd (distinct_cases first second (a:=(0,0)) (b:=(0,0)) rfl).1

private theorem forced (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    (p : Site) {r n : Nat} (above : bound r < Motif.defects (seed (translates s p)) r n) :
    ∃ b, (s,b) ∈ special ∧ ∃ j, p = later b j := by
  rcases h.or_tail mem p with low | ok
  · exact False.elim (Nat.not_lt_of_le (defects_le low n r) above)
  · exact ok

private theorem infinitely_many (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    {p u : Site} {r : Nat} (high : UnboundedOn s p u r) :
    ∃ b, (s,b) ∈ special ∧ ∀ I, ∃ i ≥ I, ∃ j, point p u i = later b j := by
  obtain ⟨a,n,above⟩ := high (bound r)
  obtain ⟨b,hb,_⟩ := forced h mem _ above
  refine ⟨b,hb,?_⟩
  intro I
  obtain ⟨L,early⟩ := limited s r ((List.range I).map (point p u))
  obtain ⟨i,N,large⟩ := high (bound r + L)
  have laterIndex : I ≤ i := by
    apply Nat.le_of_not_gt
    intro before
    have inside : point p u i ∈ (List.range I).map (point p u) :=
      List.mem_map.mpr ⟨i,List.mem_range.mpr before,rfl⟩
    obtain ⟨e,ok⟩ := (h.placed mem _).1
    have cap := early _ inside (finite_of_standard ok r) N
    omega
  obtain ⟨c,hc,j,eq⟩ := forced h mem (point p u i) (r:=r) (n:=N) (by omega)
  exact ⟨i,laterIndex,j,(unique_base hc hb) ▸ eq⟩

private theorem direction {p u b : Site}
    (many : ∀ I, ∃ i ≥ I, ∃ j, point p u i = later b j) (nz : u ≠ (0,0)) :
    ∃ d, 0 < d ∧ u = diagonal d := by
  obtain ⟨i,_,a,eq⟩ := many 0
  obtain ⟨j,hj,c,eq'⟩ := many (i+1)
  have same : u.1 = u.2 := by
    have mul : ((j:Int)-i) * (u.1-u.2) = 0 := by
      simp only [point,later,Prod.mk.injEq] at eq eq'
      simp only [Int.sub_mul,Int.mul_sub]
      omega
    rcases Int.mul_eq_zero.mp mul with e | e <;> omega
  have neg : u.1 < 0 := by
    apply Int.lt_of_not_ge
    intro ge
    have pos : 1 ≤ u.1 := by
      by_cases z : u.1 = 0
      · exact False.elim (nz (by apply Prod.ext <;> change _ = (0:Int) <;> omega))
      · omega
    obtain ⟨k,hk,m,whereAt⟩ := many ((b.1-p.1).toNat+1)
    have le := Int.mul_le_mul_of_nonneg_left pos (show (0:Int) ≤ k by omega)
    rw [Int.mul_one] at le
    simp only [point,later,Prod.mk.injEq] at whereAt
    omega
  exact ⟨(-u.1).toNat,by omega,by apply Prod.ext <;> simp only [diagonal] <;> omega⟩

theorem point_diag (p : Site) (i d : Nat) :
    point p (diagonal d) i = (p.1-((i*d:Nat):Int),p.2-((i*d:Nat):Int)) := by
  simp [point,diagonal,Int.sub_eq_add_neg,Int.mul_neg]

theorem every_other {p b : Site} {i d j : Nat}
    (meet : point p (diagonal d) i = later b j) (k : Nat) :
    point p (diagonal d) (i+2*k) = later b (j+k*d) := by
  rw [point_diag] at meet ⊢
  simp only [later,Prod.mk.injEq,Nat.add_mul,Nat.mul_assoc] at meet ⊢
  omega

theorem increment {p b : Site} {i d j : Nat}
    (meet : point p (diagonal d) i = later b j) (k : Nat) :
    point p (diagonal d) (i+k) = later b (j+k*(d/2)) ↔ d%2=0 ∨ k=0 := by
  rw [point_diag] at meet ⊢
  simp only [later,Prod.mk.injEq,Nat.add_mul] at meet ⊢
  have expand : k*d = 2*(k*(d/2)) + k*(d%2) := by
    rw [Nat.mul_left_comm 2 k (d/2),←Nat.mul_add]
    congr 1
    omega
  have digits : d%2 = 0 ∨ d%2 = 1 := by omega
  rcases digits with zero | one
  · rw [zero,Nat.mul_zero] at expand
    omega
  · rw [one,Nat.mul_one] at expand
    omega

theorem parity {p b : Site} {i d j k : Nat}
    (first : point p (diagonal d) i = later b j)
    (second : point p (diagonal d) (i+1) = later b k) : d % 2 = 0 := by
  rw [point_diag] at first second
  simp only [later,Prod.mk.injEq,Nat.add_mul,Nat.one_mul] at first second
  omega

theorem Coverage.unbounded_on (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    (p u : Site) (r : Nat) :
    UnboundedOn s p u r ↔
      5 ≤ r ∧ (∃ d, 0 < d ∧ u = diagonal d) ∧ Joins s p u := by
  constructor
  · intro high
    have nonzero : u ≠ (0,0) := by rintro rfl; exact h.stationary mem p r high
    obtain ⟨b,hb,many⟩ := infinitely_many h mem high
    have large : Unbounded s r := by
      intro B
      obtain ⟨i,n,above⟩ := high B
      exact ⟨_,n,above⟩
    obtain ⟨i,_,j,ok⟩ := many 0
    exact ⟨large.long,direction many nonzero,b,hb,i,j,ok⟩
  · rintro ⟨long,⟨d,pos,rfl⟩,b,hb,i,j,meet⟩ B
    let k := B+10
    have le := Nat.mul_le_mul_left k pos
    rw [Nat.mul_one] at le
    refine ⟨i+2*k,?_⟩
    rw [every_other meet]
    obtain ⟨n,_,above⟩ := along_special hb (j+k*d)
    exact ⟨n,Nat.lt_of_lt_of_le (by unfold k at *; omega) (above r long)⟩

theorem Coverage.tends_on (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    (p u : Site) (r : Nat) :
    TendsOn s p u r ↔
      5 ≤ r ∧ (∃ d, 0 < d ∧ d%2 = 0 ∧ u = diagonal d) ∧ Joins s p u := by
  constructor
  · intro endHigh
    obtain ⟨long,⟨d,pos,rfl⟩,line⟩ := (h.unbounded_on mem p u r).mp endHigh.unbounded
    obtain ⟨i,late⟩ := endHigh (bound r)
    obtain ⟨n,high⟩ := late i (Nat.le_refl _)
    obtain ⟨m,higher⟩ := late (i+1) (by omega)
    obtain ⟨b,hb,j,first⟩ := forced h mem _ high
    obtain ⟨c,hc,k,second⟩ := forced h mem _ higher
    have same := unique_base hb hc
    subst c
    exact ⟨long,⟨d,pos,parity first second,rfl⟩,line⟩
  · rintro ⟨long,⟨d,pos,even,rfl⟩,b,hb,i,j,meet⟩ B
    refine ⟨i+B+10,?_⟩
    intro a ha
    obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le (show i ≤ a by omega)
    have le := Nat.mul_le_mul_left k (show 1 ≤ d/2 by omega)
    rw [Nat.mul_one] at le
    rw [(increment meet k).mpr (Or.inl even)]
    obtain ⟨n,_,above⟩ := along_special hb (j+k*(d/2))
    exact ⟨n,Nat.lt_of_lt_of_le (by omega) (above r long)⟩

/-- On the odd steps following an encounter, an odd stride never
    reaches a flagged location, regardless of the window length. -/
theorem Coverage.odd_skips (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    {b p : Site} (row : (s,b) ∈ special) {d i j : Nat} (odd : d%2 = 1)
    (meet : point p (diagonal d) i = later b j) (k r n : Nat) :
    Motif.defects (seed (translates s (point p (diagonal d) (i+2*k+1)))) r n ≤
      bound r := by
  apply Nat.le_of_not_gt
  intro above
  obtain ⟨c,hc,m,second⟩ := forced h mem _ above
  have same := unique_base row hc
  subst c
  have := parity (every_other meet k) second
  omega

theorem member1176 : decoded 0x1176 ∈ catalogue := by
  apply box_mem (w:=4) (h:=4) (by decide)
  apply List.mem_filter.mpr
  exact ⟨filtered_subset _ _,by decide⟩

def unitWalk (i : Nat) :=
  seed (translates (decoded 0x1176) (point (-150,-123) (-1,-1) i))

/-- The unit diagonal walk has a linearly growing even subsequence and
    a bounded odd subsequence. The assertion concerns every index. -/
theorem Coverage.unit_example (h : Coverage) (k : Nat) :
    (∃ e, StandardFrom (unitWalk (2*k)) e ∧
      ∀ r, 5 ≤ r → k-9 ≤ Motif.defects (unitWalk (2*k)) r e) ∧
    (∀ r n, Motif.defects (unitWalk (2*k+1)) r n ≤ bound r) := by
  have row : (decoded 0x1176,(-150,-123)) ∈ special := by decide
  have meet : point (-150,-123) (diagonal 1) 0 = later (-150,-123) 0 := by decide
  constructor
  · have eq : point (-150,-123) (-1,-1) (2*k) = later (-150,-123) k := by
      simpa [diagonal] using every_other meet k
    rw [unitWalk,eq]
    exact along_special row k
  · intro r n
    have q := h.odd_skips member1176 row (by decide : 1%2 = 1) meet k r n
    simpa only [Nat.zero_add,unitWalk] using q

end Langton.Exclusion
