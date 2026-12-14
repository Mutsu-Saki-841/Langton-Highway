import ExCostCases
import ExSpace

/-! Four simultaneous extrema at an exact five-window cost. The
    equality in the hypothesis is essential for the onset and distances. -/

namespace Langton.Exclusion.Cost

def Five (s : State) (f : Nat) : Prop :=
  ∃ a, ∀ n ≥ a, Motif.defects s 5 n = f

def Ten (s : State) (g : Nat) : Prop :=
  ∃ a, ∀ n ≥ a, Motif.defects s 10 n = g

theorem End.finalFive {s e f g} (ok : End s e f g) : Five s f :=
  ⟨e,fun n le => (ok.late n le).1⟩

theorem End.finalTen {s e f g} (ok : End s e f g) : Ten s g :=
  ⟨e,fun n le => (ok.late n le).2⟩

theorem End.eqFive {s e f g m} (ok : End s e f g) (given : Five s m) : f = m := by
  obtain ⟨a,h⟩ := given
  exact (ok.late (e+a) (by omega)).1.symm.trans (h _ (by omega))

theorem End.eqTen {s e f g m} (ok : End s e f g) (given : Ten s m) : g = m := by
  obtain ⟨a,h⟩ := given
  exact (ok.late (e+a) (by omega)).2.symm.trans (h _ (by omega))

theorem to_end {s e f g} (v : Values s e f g) : End s e f g :=
  ⟨v.1,(v.2.2 e (Nat.le_refl _)).1,(v.2.2 e (Nat.le_refl _)).2⟩

private theorem least_time (p : Nat → Prop) (n : Nat) (ok : ∃ i ≤ n, p i) :
    ∃ t, p t ∧ ∀ i, p i → t ≤ i := by
  induction n with
  | zero =>
    obtain ⟨i,le,q⟩ := ok
    exact ⟨i,q,fun _ _ => by omega⟩
  | succ n ih =>
    by_cases early : ∃ i ≤ n, p i
    · exact ih early
    obtain ⟨i,le,q⟩ := ok
    refine ⟨i,q,fun j h => Nat.le_of_not_gt ?_⟩
    intro lt
    exact early ⟨j,by omega,h⟩

theorem End.earliest {s e f g} (ok : End s e f g) :
    ∃ t ≤ e, Values s t f g := by
  obtain ⟨t,start,least⟩ := least_time (StandardFrom s) e ⟨e,Nat.le_refl _,ok.standard⟩
  have le := least e ok.standard
  refine ⟨t,le,start,least,?_⟩
  intro n hn
  rw [←ok.five,←ok.ten,Motif.defects_stable _ _ _ _ start hn,
      Motif.defects_stable _ _ _ _ start hn,Motif.defects_stable _ _ _ _ start le,
      Motif.defects_stable _ _ _ _ start le]
  exact ⟨rfl,rfl⟩

/-- At any point other than the designated maximizer all four
    inequalities are strict, including the ones at each individual site. -/
structure Envelope (s : State) (e f g : Nat) : Prop where
  values : Values s e f g
  time : e + 37653 ≤ 220*f
  defects : g + 5463 ≤ 47*f
  sites : ∀ p, s.tape p = true → radius p + 425 ≤ 2*f ∧ distance p + 880 ≤ 4*f
  strict : s ≠ seed (winner f) →
    e + 37653 < 220*f ∧ g + 5463 < 47*f ∧
    ∀ p, s.tape p = true → radius p + 425 < 2*f ∧ distance p + 880 < 4*f

set_option maxHeartbeats 2500000 in
theorem row_bounds : ∀ a ∈ reports,
    288 ≤ a.five ∧ a.onset + 37653 ≤ 220*a.five ∧ a.ten + 5463 ≤ 47*a.five ∧
    (a.mask = 0x453A → a.base = (-151,-122) ∧ a.five = 288) ∧
    (a.mask ≠ 0x453A → a.onset + 37653 < 220*a.five ∧ a.ten + 5463 < 47*a.five ∧
      ∀ q ∈ decoded a.mask, radius (plus a.base q) + 425 < 2*intercept a ∧
        distance (plus a.base q) + 880 < 4*intercept a) := by
  decide +kernel

theorem deep_strict (n : Nat) :
    Deep.E n + 37653 < 220*Motif.deepTotal n ∧
    Deep.D n + 5463 < 47*Motif.deepTotal n := by
  have base : ∀ i : Fin 10,
      Deep.E i.val + 37653 < 220*Motif.deepTotal i.val ∧
      Deep.D i.val + 5463 < 47*Motif.deepTotal i.val := by decide +kernel
  have t := base ⟨n%10,Nat.mod_lt _ (by decide)⟩
  unfold Deep.E Deep.D Motif.deepTotal at t ⊢
  simp only [Nat.mod_mod,Nat.div_eq_of_lt (Nat.mod_lt n (by decide : 0 < 10))] at t
  omega

structure Terms (a : Report) (k e f g : Nat) : Prop where
  low : intercept a + k ≤ f
  time : e + 37653 ≤ 220*f
  defects : g + 5463 ≤ 47*f
  champion : a.mask = 0x453A → f = 288+k
  strict : a.mask ≠ 0x453A → e + 37653 < 220*f ∧ g + 5463 < 47*f

theorem priced {a : Report} (ha : a ∈ reports) (k : Nat) :
    ∃ e f g, Values (placedReport a k) e f g ∧ Terms a k e f g := by
  have checks := row_bounds a ha
  rw [arithmetic.1,List.mem_append,List.mem_singleton] at ha
  rcases ha with short | rfl
  · obtain ⟨j,_,rfl⟩ := List.mem_map.mp short
    refine ⟨_,_,_,short_values j k,?_⟩
    have e : Short.E j (offset j+k) = (shortReport j).onset + 220*k := by
      simp [shortReport,Short.E,Nat.mul_add,Nat.add_assoc]
    have f : Motif.shortTotal j (offset j+k) = (shortReport j).five + k := by
      simp [shortReport,Motif.shortTotal,Nat.add_assoc]
    have g : Short.D j (offset j+k) = (shortReport j).ten + 47*k := by
      simp [shortReport,Short.D,Nat.mul_add,Nat.add_assoc]
    rw [e,f,g]
    refine ⟨by unfold intercept; omega,by omega,by omega,?_,?_⟩
    · intro same; rw [(checks.2.2.2.1 same).2]
    · intro other
      have := checks.2.2.2.2 other
      omega
  · refine ⟨_,_,_,deep_values k,?_⟩
    have floor := deep_floor k
    have strict := deep_strict (3+k)
    refine ⟨by unfold intercept; omega,by omega,by omega,?_,fun _ => strict⟩
    intro bad
    exact False.elim ((by decide : deepReport.mask ≠ 0x453A) bad)

theorem winner_id {a : Report} (ha : a ∈ reports) {k e f g : Nat}
    (bounds : Terms a k e f g) (name : a.mask = 0x453A) :
    placedReport a k = seed (winner f) := by
  have b := ((row_bounds a ha).2.2.2.1 name).1
  unfold placedReport winner
  rw [bounds.champion name,name,b]
  congr 2
  apply Prod.ext <;> simp only [later] <;> omega

theorem limits {a : Report} (ha : a ∈ reports) {k e f g : Nat}
    (bounds : Terms a k e f g) (p : Site) (ink : (placedReport a k).tape p = true) :
    (radius p + 425 ≤ 2*f ∧ distance p + 880 ≤ 4*f) ∧
    (a.mask ≠ 0x453A → radius p + 425 < 2*f ∧ distance p + 880 < 4*f) := by
  obtain ⟨q,hq,rfl⟩ := List.mem_map.mp (seed_support ink)
  have eq : plus (later a.base k) q = later (plus a.base q) k := by
    apply Prod.ext <;> simp only [plus,later] <;> omega
  rw [eq]
  have x := radius_step (plus a.base q) k
  have y := distance_step (plus a.base q) k
  have lower := bounds.low
  constructor
  · have := spatial_data a ha q hq
    omega
  · intro other
    have := ((row_bounds a ha).2.2.2.2 other).2.2 q hq
    omega

theorem flagged {s : State} (flag : Flagged s) :
    ∃ e f g, 288 ≤ f ∧ Envelope s e f g := by
  obtain ⟨row,hr,k,rfl⟩ := flag
  rw [←arithmetic.2.1] at hr
  obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hr
  change ∃ e f g, 288 ≤ f ∧ Envelope (placedReport a k) e f g
  obtain ⟨e,f,g,v,t⟩ := priced ha k
  have min : 288 ≤ f := by
    have h := (row_bounds a ha).1
    have low := t.low
    unfold intercept at low
    omega
  refine ⟨e,f,g,min,v,t.time,t.defects,fun p hp => (limits ha t p hp).1,?_⟩
  intro different
  have other : a.mask ≠ 0x453A := fun h => different (winner_id ha t h)
  exact ⟨(t.strict other).1,(t.strict other).2,
    fun p hp => (limits ha t p hp).2 other⟩

theorem direct_high {box s e f g} (a : Facts box s e f g) (large : 8012 ≤ f) :
    ∃ t, Envelope s t f g := by
  obtain ⟨sites,le,_⟩ := a.large large
  obtain ⟨t,lt,values⟩ := a.toEnd.earliest
  unfold limit at le
  have ten := a.tenMax
  have strict (p : Site) (hp : s.tape p = true) :
      radius p + 425 < 2*f ∧ distance p + 880 < 4*f := by
    have hp' := of_decide_eq_true (sites p hp)
    unfold radius distance
    omega
  refine ⟨t,values,by omega,by omega,?_,fun _ => ⟨by omega,by omega,strict⟩⟩
  intro p hp
  have := strict p hp
  omega

theorem Census.four (h : Census) {s : State} (head : s.head = origin)
    (dom : Domain s) {f : Nat} (given : Five s f) (large : 8012 ≤ f) :
    ∃ e g, Envelope s e f g := by
  rcases h.domain head dom with ⟨e,a,g,info⟩ | flag
  · obtain rfl := info.toEnd.eqFive given
    obtain ⟨t,ok⟩ := direct_high info large
    exact ⟨t,g,ok⟩
  · obtain ⟨e,a,g,_,ok⟩ := flagged flag
    obtain rfl := (to_end ok.values).eqFive given
    exact ⟨e,g,ok⟩

theorem Census.large_cases (h : Census) {s : State} (head : s.head = origin)
    (dom : Domain s) {f : Nat} (given : Five s f) (large : 8012 ≤ f) :
    Flagged s ∨ ∃ g, Isolated s f g := by
  rcases h.domain head dom with ⟨e,a,g,info⟩ | flag
  · obtain rfl := info.toEnd.eqFive given
    exact Or.inr ⟨g,(info.large large).2.2⟩
  · exact Or.inl flag

theorem Census.only_rays (h : Census) {s : State} (head : s.head = origin)
    (dom : Domain s) {f : Nat} (given : Five s f) (large : 8631 ≤ f) : Flagged s := by
  rcases h.domain head dom with ⟨e,a,g,info⟩ | flag
  · obtain rfl := info.toEnd.eqFive given
    exact False.elim (Nat.not_lt_of_le info.fiveMax large)
  · exact flag

theorem champion (f : Nat) (large : 288 ≤ f) :
    let s := seed (winner f)
    let b : Site := (425-2*(f:Int),454-2*(f:Int))
    let q := plus b (0,1)
    s.head = origin ∧ Domain s ∧ Flagged s ∧ TightCorner s b ∧ s.tape q = true ∧
    Values s (220*f-37653) f (47*f-5463) ∧
    radius b = radius q ∧ radius q+425 = 2*f ∧ distance q+880 = 4*f := by
  let k := f-288
  have eq : corner453A k = (425-2*(f:Int),454-2*(f:Int)) := by
    apply Prod.ext <;> simp only [corner453A,later,k] <;> omega
  have id : state453A k = seed (winner f) := by rw [state453A,winner,eq]
  obtain ⟨dom,flag,corner,ink⟩ := locations453A k
  rw [id] at dom flag
  rw [id,eq] at corner ink
  have val := values453A k
  rw [id,show 25707+220*k = 220*f-37653 by unfold k; omega,
      show 288+k=f by unfold k; omega,
      show 8073+47*k=47*f-5463 by unfold k; omega] at val
  refine ⟨rfl,dom,flag,corner,ink,val,?_,?_,?_⟩ <;>
    simp only [radius,distance,plus] <;> omega

end Langton.Exclusion.Cost
