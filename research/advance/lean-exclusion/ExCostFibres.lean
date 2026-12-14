import ExCostFibreCode

/-! The decoder lists actual initial states with no repetitions.
    Its length counts physical boards, not arbitrary bounding frames. -/

namespace Langton.Exclusion.Cost.Fibre

inductive Key where
  | short (j : Fin 17)
  | long
  | point
deriving DecidableEq

def keys (box : Bool) (f : Nat) :=
  (List.finRange 17).map Key.short ++
    (if f%63 ∈ residues then [Key.long] else []) ++
    (if f ∈ isolatedFees box then [Key.point] else [])

def stateAt (f : Nat) : Key → State
  | .short j => seed (translates (shortCase j).1 (later (shortCase j).2 (f-base j)))
  | .long => seed (translates deepCase.1 (later deepCase.2 (index f-3)))
  | .point => seed (chosen f).1.1

def onset (f : Nat) : Key → Nat
  | .short j => Short.E j (shortIndex j f)
  | .long => Deep.E (index f)
  | .point => (chosen f).2.1

def score10 (f : Nat) : Key → Nat
  | .short j => Short.D j (shortIndex j f)
  | .long => Deep.D (index f)
  | .point => (chosen f).1.2.2

def allStates (box : Bool) (f : Nat) := (keys box f).map (stateAt f)

def size (box : Bool) (f : Nat) :=
  17 + (if f%63 ∈ residues then 1 else 0) + (if f ∈ isolatedFees box then 1 else 0)

def Scope (box : Bool) (s : State) : Prop := if box then ∃ p, InRectangle s p 4 4 else Domain s

theorem from_box {s} {p} (ok : InRectangle s p 4 4) (b : Bool) : Scope b s := by
  cases b
  · exact Or.inl ⟨p,ok⟩
  · exact ⟨p,ok⟩

theorem scope_domain {b s} (ok : Scope b s) : Domain s := by
  cases b
  · exact ok
  · exact Or.inl ok

theorem using_short (b f) (j) : Key.short j ∈ keys b f :=
  List.mem_append_left _ (List.mem_append_left _ (List.mem_map.mpr ⟨j,List.mem_finRange j,rfl⟩))

theorem using_long (b f) : Key.long ∈ keys b f ↔ f%63 ∈ residues := by
  unfold keys
  split <;> split <;> simp_all

theorem using_point (b f) : Key.point ∈ keys b f ↔ f ∈ isolatedFees b := by
  unfold keys
  split <;> split <;> simp_all

theorem no_repeat (b f) : (keys b f).Nodup := by
  unfold keys
  split <;> split <;> decide +kernel

theorem total (b f) : (allStates b f).length = size b f := by
  simp only [allStates,List.length_map,keys,size,List.length_append,List.length_finRange]
  split <;> split <;> rfl

theorem data (runs : HotRuns) (timed : HotTimes) {b f i} (large : 8012 ≤ f)
    (entry : i ∈ keys b f) :
    (stateAt f i).head = origin ∧ Scope b (stateAt f i) ∧
    Values (stateAt f i) (onset f i) f (score10 f i) := by
  cases i with
  | short j =>
    refine ⟨rfl,from_box (box_of_mask _ _) _,?_⟩
    have a := short_values j (f-base j)
    rw [short_total,show base j + (f-base j) = f by have := (short_base j).1; omega] at a
    exact a
  | long =>
    obtain ⟨le,eq⟩ := decode large ((using_long b f).mp entry)
    refine ⟨rfl,from_box (box_of_mask 0x4238 (later deepCase.2 (index f-3))) b,?_⟩
    have a := deep_values (index f-3)
    rw [show 3+(index f-3) = index f by omega,eq] at a
    exact a
  | point =>
    obtain ⟨hz,here,eq,_,_⟩ := single_decode b f ((using_point b f).mp entry)
    have v := exact_six runs timed (chosen f) hz
    rw [eq] at v
    refine ⟨rfl,?_,v⟩
    have z := selected here
    cases b
    · exact in_domain z.1
    · exact (hot_boxes z.1).mpr (z.2 rfl)

theorem cover {h : Census} {b : Bool} {f s} (large : 8012 ≤ f)
    (head : s.head = origin) (dom : Scope b s) (given : Five s f) :
    ∃ i ∈ keys b f, stateAt f i = s := by
  rcases h.large_cases head (scope_domain dom) given large with
      ⟨a,ha,k,rfl⟩ | ⟨g,z,hz,rfl,rfl,rfl⟩
  · rcases (special_iff _).mp ha with ⟨j,rfl⟩ | rfl
    · have eq := (to_end (short_values j k)).eqFive given
      rw [short_total] at eq
      exact ⟨.short j,using_short b f j,by rw [stateAt,show f-base j=k by omega]⟩
    · have eq := (to_end (deep_values k)).eqFive given
      obtain ⟨mem,same⟩ := deep_decode eq
      exact ⟨.long,(using_long b f).mpr mem,by rw [stateAt,same]; simp⟩
  · have hz' : z ∈ select b := by
      cases b
      · exact hz
      · exact (hot_boxes hz).mp dom
    obtain ⟨mem,same⟩ := single_code b z hz'
    exact ⟨.point,(using_point _ _).mpr mem,by rw [stateAt,same]⟩

theorem disjoint {b f i j} (large : 8012 ≤ f) (a : i ∈ keys b f) (d : j ∈ keys b f)
    (eq : onset f i = onset f j ∨ score10 f i = score10 f j) : i = j := by
  have upper : Key.long ∈ keys b f →
      onset f .long ≤ 110*f ∧ 100*f ≤ onset f .long+220000 ∧
      score10 f .long ≤ 22*f ∧ 21*f ≤ score10 f .long+2475 := by
    intro mem
    have t := deep_range (index f)
    rw [(decode large ((using_long b f).mp mem)).2] at t
    exact t
  have lower : Key.point ∈ keys b f →
      onset f .point ≤ 320197 ∧ score10 f .point+2475 < 21*f :=
    fun mem => (single_decode b f ((using_point b f).mp mem)).2.2.2
  have top (k) : 110*f < onset f (.short k) ∧ 22*f < score10 f (.short k) :=
    short_range k large
  cases i <;> cases j
  · exact congrArg Key.short (short_decode _ _ large eq)
  · rename_i k; have := upper d; have := top k; omega
  · rename_i k; have := lower d; have := top k; omega
  · rename_i k; have := upper a; have := top k; omega
  · rfl
  · have := upper a; have := lower d; omega
  · rename_i k; have := lower a; have := top k; omega
  · have := lower a; have := upper d; omega
  · rfl

theorem values_eq {s e f g t u} (left : Values s e f g) (right : Values s t f u) :
    e = t ∧ g = u := by
  exact ⟨Nat.le_antisymm (left.2.1 _ right.1) (right.2.1 _ left.1),
    (to_end left).eqTen (to_end right).finalTen⟩

theorem exact_list (h : Census) (runs : HotRuns) (timed : HotTimes)
    (b f) (large : 8012 ≤ f) :
    (allStates b f).Nodup ∧ (allStates b f).length = size b f ∧
    (∀ s, s ∈ allStates b f ↔ s.head = origin ∧ Scope b s ∧ Five s f) := by
  refine ⟨?_,total b f,?_⟩
  · rw [allStates,List.Nodup,List.pairwise_map]
    refine List.Pairwise.imp_of_mem ?_ (no_repeat b f)
    intro i j hi hj different same
    have first := (data runs timed large hi).2.2
    have second := (data runs timed large hj).2.2
    rw [same] at first
    exact different (disjoint large hi hj (Or.inl (values_eq first second).1))
  · intro s
    rw [allStates,List.mem_map]
    constructor
    · rintro ⟨i,mem,rfl⟩
      obtain ⟨head,dom,v⟩ := data runs timed large mem
      exact ⟨head,dom,(to_end v).finalFive⟩
    · rintro ⟨head,dom,price⟩
      exact cover (h:=h) large head dom price

theorem recover (h : Census) (runs : HotRuns) (timed : HotTimes)
    {s t : State} {f e g e' g'} (large : 8012 ≤ f)
    (head : s.head = origin) (dom : Domain s) (v : Values s e f g)
    (head' : t.head = origin) (dom' : Domain t) (v' : Values t e' f g')
    (same : e = e' ∨ g = g') : s = t := by
  obtain ⟨i,hi,rfl⟩ := cover (h:=h) (b:=false) large head dom (to_end v).finalFive
  obtain ⟨j,hj,rfl⟩ := cover (h:=h) (b:=false) large head' dom' (to_end v').finalFive
  have a := values_eq (data runs timed large hi).2.2 v
  have d := values_eq (data runs timed large hj).2.2 v'
  have : i = j := disjoint large hi hj (by omega)
  rw [this]

theorem price_last (b : Bool) : 8630 ∈ isolatedFees b ∧
    ∀ f ∈ isolatedFees b, f ≤ 8630 := by
  cases b <;> decide +kernel

theorem overlap : ∀ b : Bool, (isolatedFees b).all
    (fun f => decide (f%63 ∈ residues ↔ f = 8605)) = true := by decide +kernel

theorem range (b : Bool) (f : Nat) :
    17 ≤ size b f ∧ size b f ≤ 19 ∧ (size b f = 19 ↔ f = 8605) := by
  have both (eq : f = 8605) : f%63 ∈ residues ∧ f ∈ isolatedFees b := by
    rw [eq]
    cases b <;> decide
  have alone (mem : f ∈ isolatedFees b) : f%63 ∈ residues ↔ f = 8605 :=
    of_decide_eq_true (List.all_eq_true.mp (overlap b) _ mem)
  unfold size
  split <;> split <;> simp_all
  all_goals intro eq; have := (both eq).2; subst f; contradiction

theorem late {b : Bool} {f} (high : 8631 ≤ f) :
    size b f = 17 + (if f%63 ∈ residues then 1 else 0) := by
  have miss : f ∉ isolatedFees b := fun mem => by have := (price_last b).2 _ mem; omega
  simp [size,miss]

theorem no_symmetry : ∀ p : Fin 63,
    (∀ u ∈ residues, (u+p.val)%63 ∈ residues) → p.val = 0 := by decide +kernel

theorem period (b : Bool) (n d : Nat) (positive : 0 < d) :
    (∀ f ≥ n, (allStates b f).length = (allStates b (f+d)).length)
      ↔ 8631 ≤ n ∧ d%63 = 0 := by
  simp only [total]
  constructor
  · intro same
    have period0 : d%63 = 0 := by
      apply no_symmetry ⟨d%63,Nat.mod_lt _ (by decide)⟩
      intro u hu
      have small : ∀ v ∈ residues, v < 63 := by decide
      have le := small u hu
      let f := 63*(n+8631)+u
      have eq := same f (by unfold f; omega)
      rw [late (by unfold f; omega),late (by unfold f; omega),
          show f%63 = u by unfold f; omega,if_pos hu] at eq
      have congr : (u+(⟨d%63,Nat.mod_lt _ (by decide)⟩ : Fin 63).val)%63 = (f+d)%63 := by
        dsimp only [f]; omega
      rw [congr]
      split at eq <;> first | assumption | omega
    refine ⟨?_,period0⟩
    apply Nat.le_of_not_gt
    intro lt
    have eq := same 8630 (by omega)
    rw [late (f:=8630+d) (by omega),show (8630+d)%63 = 8630%63 by omega,
        size,if_pos (price_last b).1] at eq
    omega
  · rintro ⟨long,mod⟩ f hf
    rw [late (by omega),late (by omega),show (f+d)%63 = f%63 by omega]

theorem observations (h : Census) (runs : HotRuns) (timed : HotTimes)
    {f} (large : 8012 ≤ f) (b : Bool) (s : State) (e g : Nat) :
    (s.head = origin ∧ Scope b s ∧ Values s e f g) ↔
    ∃ i ∈ keys b f, stateAt f i = s ∧ onset f i = e ∧ score10 f i = g := by
  constructor
  · rintro ⟨head,scope,v⟩
    obtain ⟨i,hi,rfl⟩ := cover (h:=h) large head scope (to_end v).finalFive
    exact ⟨i,hi,rfl,values_eq (data runs timed large hi).2.2 v⟩
  · rintro ⟨i,hi,rfl,rfl,rfl⟩
    exact data runs timed large hi

theorem observations_unique (h : Census) (runs : HotRuns) (timed : HotTimes)
    {s t : State} {f : Nat} (large : 8012 ≤ f)
    (head : s.head = origin) (dom : Domain s) (five : Five s f)
    (head' : t.head = origin) (dom' : Domain t) (five' : Five t f)
    (same : (∃ e, First s e ∧ First t e) ∨ (∃ g, Ten s g ∧ Ten t g)) : s = t := by
  obtain ⟨i,hi,rfl⟩ := cover (h:=h) (b:=false) large head dom five
  obtain ⟨j,hj,rfl⟩ := cover (h:=h) (b:=false) large head' dom' five'
  have a := (data runs timed large hi).2.2
  have d := (data runs timed large hj).2.2
  apply recover h runs timed large head dom a head' dom' d
  rcases same with ⟨e,x,y⟩ | ⟨g,x,y⟩
  · exact Or.inl ((values_eq a (x.values (to_end a))).1.trans
      (values_eq d (y.values (to_end d))).1.symm)
  · exact Or.inr (((to_end a).eqTen x).trans ((to_end d).eqTen y).symm)

end Langton.Exclusion.Cost.Fibre
