import ExIdentity

/-! Two sharp spatial bounds shared by all exceptional half-lines.
    The norms are taken on individual black sites. The infinity bound
    also holds for an anchor formed from the minimum coordinates. -/

namespace Langton.Exclusion

def radius (p : Site) : Nat := max p.1.natAbs p.2.natAbs
def distance (p : Site) : Nat := p.1.natAbs + p.2.natAbs

/-- The capped intercept avoids treating the deep row as an affine law
    of period one. Only a lower bound on that row is needed. -/
def intercept (a : Report) : Nat := min a.five 300

set_option maxHeartbeats 1800000 in
theorem spatial_data :
    ∀ a ∈ reports, ∀ q ∈ decoded a.mask,
      radius (plus a.base q) + 425 ≤ 2 * intercept a ∧
      distance (plus a.base q) + 880 ≤ 4 * intercept a := by
  decide +kernel

theorem deep_floor (k : Nat) : 300+k ≤ Motif.deepTotal (3+k) := by
  have lo : ∀ i : Fin 10,
      2532 ≤ [3060,2599,3024,2637,2532,2998,2861,3183,2873,3992][i.val]?.getD 0 := by
    decide
  have boundAt := lo ⟨(3+k)%10, Nat.mod_lt _ (by decide)⟩
  unfold Motif.deepTotal
  dsimp only at boundAt
  omega

def placedReport (a : Report) (k : Nat) : State :=
  seed (translates (decoded a.mask) (later a.base k))

theorem report_floor {a : Report} (ha : a ∈ reports) (k : Nat) :
    ∃ e, StandardFrom (placedReport a k) e ∧
      ∀ r, 5 ≤ r → intercept a + k ≤ Motif.defects (placedReport a k) r e := by
  rw [arithmetic.1,List.mem_append,List.mem_singleton] at ha
  rcases ha with short | rfl
  · obtain ⟨j,_,rfl⟩ := List.mem_map.mp short
    have entry := short_values j k
    refine ⟨Short.E j (offset j+k),entry.1,?_⟩
    intro r hr
    have total := (entry.2.2 _ (Nat.le_refl _)).1
    rw [Motif.five_exact] at total
    apply Nat.le_trans _ (Motif.count_le _ _ _ hr)
    change _ ≤ Motif.count (seed (translates (shortCase j).1
      (later (shortCase j).2 k))) (Short.E j (offset j+k))
    rw [total]
    simp only [intercept,shortReport,Motif.shortTotal]
    omega
  · have entry := deep_values k
    refine ⟨Deep.E (3+k),entry.1,?_⟩
    intro r hr
    have total := (entry.2.2 _ (Nat.le_refl _)).1
    rw [Motif.five_exact] at total
    apply Nat.le_trans _ (Motif.count_le _ _ _ hr)
    exact Nat.le_trans (Nat.add_le_add_right (Nat.min_le_right _ 300) k)
      (Nat.le_trans (deep_floor k) (Nat.le_of_eq total.symm))

theorem radius_step (p : Site) (k : Nat) : radius (later p k) ≤ radius p + 2*k := by
  simp only [radius,later]
  omega

theorem distance_step (p : Site) (k : Nat) :
    distance (later p k) ≤ distance p + 4*k := by
  simp only [distance,later]
  omega

/-- Each initial black site forces both lower bounds simultaneously.
    They hold for the stabilized finite counts at all lengths from five. -/
theorem Flagged.spatial {s : State} (flag : Flagged s) :
    ∃ e, StandardFrom s e ∧ ∀ r, 5 ≤ r → ∀ q, s.tape q = true →
      radius q + 425 ≤ 2 * Motif.defects s r e ∧
      distance q + 880 ≤ 4 * Motif.defects s r e := by
  obtain ⟨row,hr,k,rfl⟩ := flag
  rw [←arithmetic.2.1] at hr
  obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hr
  change ∃ e, StandardFrom (placedReport a k) e ∧ ∀ r, 5 ≤ r →
    ∀ q, (placedReport a k).tape q = true →
      radius q + 425 ≤ 2 * Motif.defects (placedReport a k) r e ∧
      distance q + 880 ≤ 4 * Motif.defects (placedReport a k) r e
  obtain ⟨e,std,good⟩ := report_floor ha k
  refine ⟨e,std,?_⟩
  intro r hr q hq
  have floor := good r hr
  obtain ⟨p,hp,rfl⟩ := List.mem_map.mp (seed_support hq)
  have clear := spatial_data a ha p hp
  have eq : plus (later a.base k) p = later (plus a.base p) k := by
    apply Prod.ext <;> simp only [plus,later] <;> omega
  rw [eq]
  have rstep := radius_step (plus a.base p) k
  have dstep := distance_step (plus a.base p) k
  omega

def Outside (B : Nat) (q : Site) : Prop :=
  2*B < radius q + 425 ∨ 4*B < distance q + 880

theorem Coverage.spatial_iff (h : Coverage) {s : State}
    (head : s.head = origin) (dom : Domain s) {r B : Nat}
    (long : 5 ≤ r) (big : bound r ≤ B)
    (far : ∃ q, s.tape q = true ∧ Outside B q) :
    (∃ n, B < Motif.defects s r n) ↔ Flagged s := by
  constructor
  · rintro ⟨n,above⟩
    rcases h.locations head dom with low | flag
    · exact False.elim (Nat.not_lt_of_le (Nat.le_trans (defects_le low n r) big) above)
    · exact flag
  · intro flag
    obtain ⟨e,_,lower⟩ := flag.spatial
    obtain ⟨q,hq,whereAt⟩ := far
    have := lower r long q hq
    exact ⟨e,by unfold Outside at whereAt; omega⟩

def TightCorner (s : State) (b : Site) : Prop :=
  (∀ p, s.tape p = true → b.1 ≤ p.1 ∧ b.2 ≤ p.2) ∧
  (∃ p, s.tape p = true ∧ p.1 = b.1) ∧
  (∃ p, s.tape p = true ∧ p.2 = b.2)

theorem Coverage.radius_iff (h : Coverage) {s : State} {b : Site}
    (head : s.head = origin) (dom : Domain s) (corner : TightCorner s b) {r B : Nat}
    (long : 5 ≤ r) (big : bound r ≤ B) (far : 2*B < radius b + 425) :
    (∃ n, B < Motif.defects s r n) ↔ Flagged s := by
  apply h.spatial_iff head dom long big
  obtain ⟨_,⟨p,hp,px⟩,⟨q,hq,qy⟩⟩ := corner
  unfold radius at far
  by_cases left : b.2.natAbs ≤ b.1.natAbs
  · exact ⟨p,hp,Or.inl (by unfold radius; rw [px]; omega)⟩
  · exact ⟨q,hq,Or.inl (by unfold radius; rw [qy]; omega)⟩

def corner453A (k : Nat) : Site := later (-151,-122) k
def state453A (k : Nat) : State := seed (translates (decoded 0x453A) (corner453A k))

theorem values453A (k : Nat) :
    Values (state453A k) (25707+220*k) (288+k) (8073+47*k) := by
  let j : Fin 17 := ⟨4,by decide⟩
  have row : shortCase j = (decoded 0x453A,(-151,-122)) := by decide +kernel
  have e := short_values j k
  rw [row] at e
  change Values _ (25047+220*(3+k)) (285+(3+k)) (7932+47*(3+k)) at e
  rw [show 25707+220*k = 25047+220*(3+k) by omega,show 288+k = 285+(3+k) by omega,
    show 8073+47*k = 7932+47*(3+k) by omega]
  exact e

theorem locations453A (k : Nat) :
    Domain (state453A k) ∧ Flagged (state453A k) ∧
    TightCorner (state453A k) (corner453A k) ∧
    (state453A k).tape (plus (corner453A k) (0,1)) = true := by
  have back (q : Site) (hq : q ∈ decoded 0x453A) :
      (state453A k).tape (plus (corner453A k) q) = true :=
    List.contains_iff_mem.mpr (List.mem_map.mpr ⟨q,hq,rfl⟩)
  have x := back (0,1) (by decide)
  have y := back (1,0) (by decide)
  have rect : InRectangle (state453A k) (corner453A k) 4 4 := by
    intro q hq
    obtain ⟨u,hu,rfl⟩ := List.mem_map.mp (seed_support hq)
    have lo := (grid_iff 4 4 u).mp (List.mem_filter.mp hu).1
    simp only [plus]
    omega
  refine ⟨Or.inl ⟨_,rect⟩,?_,⟨?_,⟨_,x,by simp [plus]⟩,⟨_,y,by simp [plus]⟩⟩,x⟩
  · exact ⟨(decoded 0x453A,(-151,-122)),by decide,k,rfl⟩
  · intro p hp
    have := rect p hp
    omega

theorem prefix_mono (s : State) (r n m : Nat) (le : n ≤ m) :
    Motif.defects s r n ≤ Motif.defects s r m := by
  obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le le
  induction k with
  | zero => exact Nat.le_refl _
  | succ k ih =>
    refine Nat.le_trans (ih (by omega)) ?_
    rw [Nat.add_succ,Motif.defects,Motif.defects,List.range_succ,List.filter_append,
      List.length_append]
    exact Nat.le_add_right _ _

/-- Both additive constants and the strict tests are attained at a
    single site of a single flagged board, for every budget from 288. -/
theorem spatial_sharp (B : Nat) (large : 288 ≤ B) :
    ∃ s b q, s.head = origin ∧ Domain s ∧ Flagged s ∧ TightCorner s b ∧
      s.tape q = true ∧ radius q = radius b ∧ radius q + 425 = 2*B ∧
      distance q + 880 = 4*B ∧
      Values s (25707+220*(B-288)) B (8073+47*(B-288)) ∧
      ∀ n, Motif.defects s 5 n ≤ B := by
  let k := B-288
  obtain ⟨dom,flag,corner,black⟩ := locations453A k
  have eq := values453A k
  rw [show 288+k = B by unfold k; omega] at eq
  refine ⟨state453A k,corner453A k,_,rfl,dom,flag,corner,black,?_,?_,?_,eq,?_⟩
  · simp only [radius,plus,corner453A,later]
    omega
  · simp only [radius,plus,corner453A,later,k]
    omega
  · simp only [distance,plus,corner453A,later,k]
    omega
  · intro n
    let e := 25707 + 220*k
    exact Nat.le_trans (prefix_mono _ _ n (n+e) (by omega))
      (Nat.le_of_eq (eq.2.2 _ (by unfold e; omega)).1)

end Langton.Exclusion
