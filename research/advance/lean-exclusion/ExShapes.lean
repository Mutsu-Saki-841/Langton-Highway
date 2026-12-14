import ExCoverage

/-! An edge-connected set of k cells can always be grown one cell at a
    time. The grid data below are generated in Lean, with no shape census
    as an assumption. -/

namespace Langton.Exclusion

def Support (s : State) (l : Shape) : Prop := ∀ p, s.tape p = true ↔ p ∈ l

def AtMost (s : State) (m : Nat) : Prop :=
  ∃ l : Shape, l.Nodup ∧ l.length ≤ m ∧ Support s l

theorem state_eq {s : State} {l : Shape} (originHead : s.head = origin)
    (supp : Support s l) : s = seed l := by
  cases s with
  | mk head tape =>
    change head = origin at originHead
    subst head
    apply congrArg (State.mk origin)
    funext p
    rw [Bool.eq_iff_iff,List.contains_iff_mem]
    exact supp p

theorem crossing_edge {s : State} {a b : Site} (h : BlackPath s a b) (l : Shape)
    (left : a ∈ l) (right : b ∉ l) :
    ∃ x ∈ l, ∃ y ∉ l, s.tape y = true ∧ FourAdjacent x y := by
  induction h with
  | stay => contradiction
  | link _ black e => exact ⟨_,left,_,right,black,e⟩
  | @join _ mid _ _ _ ia ib =>
    by_cases inside : mid ∈ l
    · exact ib inside right
    · exact ia left inside

theorem adjacent_mem {x y p : Site} (h : FourAdjacent (plus p x) y) :
    minus y p ∈ adjacent x := by
  simp [FourAdjacent,plus] at h
  simp [adjacent,minus]
  omega

theorem normalized_perm (p : Site) (s : Shape) :
    ∃ b, List.Perm (translates (sortedShift s) b) (translates s p) := by
  let x := s.foldl (fun a q => min a q.1) 0
  let y := s.foldl (fun a q => min a q.2) 0
  let b := plus p (x,y)
  refine ⟨b,?_⟩
  have eq : plus b ∘ (fun q => minus q (x,y)) = plus p := by
    funext q
    apply Prod.ext <;> simp only [Function.comp_apply,b,plus,minus] <;> omega
  unfold translates sortedShift
  apply List.Perm.trans (List.Perm.map (plus b) (List.mergeSort_perm _ _))
  rw [List.map_map,eq]

theorem grow_next {n : Nat} {s : Shape} {p v a : Site} (mem : s ∈ shapes n)
    (pa : a ∈ translates s p) (outside : v ∉ translates s p) (adj : FourAdjacent a v) :
    ∃ t ∈ shapes (n+1), ∃ b, List.Perm (translates t b) (v :: translates s p) := by
  obtain ⟨z,hz,rfl⟩ := List.mem_map.mp pa
  let q := minus v p
  have shift : plus p q = v := by apply Prod.ext <;> simp [q,plus,minus] <;> omega
  have missing : q ∉ s := fun h => outside (List.mem_map.mpr ⟨_,h,shift⟩)
  obtain ⟨b,perm⟩ := normalized_perm p (q :: s)
  refine ⟨sortedShift (q :: s),?_,b,?_⟩
  · rw [shapes,mem_distinct,List.mem_flatMap]
    refine ⟨s,mem,List.mem_flatMap.mpr ⟨z,hz,List.mem_map.mpr ⟨q,?_,rfl⟩⟩⟩
    exact List.mem_filter.mpr ⟨adjacent_mem adj,by simp [missing]⟩
  · simpa only [translates,List.map_cons,shift] using perm

theorem seed_support {p : Site} {s : Shape} (ht : (seed s).tape p = true) : p ∈ s :=
  List.contains_iff_mem.mp ht

theorem length_subset {l a : Shape} (unique : l.Nodup) (subset : l ⊆ a) :
    l.length ≤ a.length := by
  induction l generalizing a with
  | nil => simp
  | cons p l ih =>
    obtain ⟨outside,uniq⟩ := List.nodup_cons.mp unique
    have inA := subset (List.mem_cons_self ..)
    have shorter : l ⊆ a.erase p := by
      intro q hq
      have ne : q ≠ p := by intro e; exact outside (e ▸ hq)
      exact (List.mem_erase_of_ne ne).mpr (subset (List.mem_cons_of_mem _ hq))
    have e := ih uniq shorter
    have pos := List.length_pos_of_mem inA
    rw [List.length_erase_of_mem inA] at e
    simp only [List.length_cons]
    omega

theorem outside_point {l a : Shape} (unique : l.Nodup) (lt : a.length < l.length) :
    ∃ p ∈ l, p ∉ a := by
  apply Classical.byContradiction
  intro no
  apply Nat.not_le_of_lt lt
  apply length_subset unique
  intro p hp
  exact Classical.byContradiction (fun q => no ⟨p,hp,q⟩)

theorem equal_support {l a : Shape} (unique : a.Nodup) (subset : a ⊆ l)
    (eq : a.length = l.length) : ∀ p, p ∈ l ↔ p ∈ a := by
  intro p
  refine ⟨?_,fun h => subset h⟩
  intro hp
  apply Classical.byContradiction
  intro no
  have h : p :: a ⊆ l := by
    intro q hq
    rcases List.mem_cons.mp hq with rfl | mem
    · exact hp
    · exact subset mem
  have v := length_subset (List.nodup_cons.mpr ⟨no,unique⟩) h
  rw [List.length_cons] at v
  omega

theorem grow_within {s : State} {l : Shape} (conn : FourConnected s)
    (unique : l.Nodup) (supp : Support s l) (n : Nat) (hn : n < l.length) :
    ∃ t ∈ shapes n, ∃ p, (translates t p).Nodup ∧
      (translates t p).length = n+1 ∧ translates t p ⊆ l := by
  induction n with
  | zero =>
    obtain ⟨p,hp⟩ := List.exists_mem_of_length_pos hn
    refine ⟨[(0,0)],by simp [shapes],p,?_⟩
    simp [translates,plus,hp]
  | succ n ih =>
    obtain ⟨t,mem,p,nd,sz,sub⟩ := ih (by omega)
    obtain ⟨a,ha⟩ := List.exists_mem_of_length_pos
      (by rw [sz]; omega : 0 < (translates t p).length)
    obtain ⟨b,hb,no⟩ := outside_point (a:=translates t p) unique (by omega)
    have path := conn a b ((supp a).mpr (sub ha)) ((supp b).mpr hb)
    obtain ⟨x,hx,y,hy,black,adj⟩ := crossing_edge path _ ha no
    obtain ⟨u,hu,q,perm⟩ := grow_next mem hx hy adj
    refine ⟨u,hu,q,perm.nodup_iff.mpr (List.nodup_cons.mpr ⟨hy,nd⟩),?_,?_⟩
    · rw [perm.length_eq,List.length_cons,sz]
    · intro w hw
      rcases List.mem_cons.mp (perm.mem_iff.mp hw) with rfl | h
      · exact (supp _).mp black
      · exact sub h

theorem connected_cover {s : State} {m : Nat} (head : s.head = origin)
    (conn : FourConnected s) (finite : AtMost s m) :
    s = seed [] ∨ ∃ t ∈ connectedShapes m, ∃ p, s = seed (translates t p) := by
  obtain ⟨l,nd,sz,supp⟩ := finite
  by_cases empty : l = []
  · subst l
    exact Or.inl (state_eq head supp)
  right
  have h : 0 < l.length := by cases l <;> simp_all
  obtain ⟨t,mem,p,nt,len,sub⟩ := grow_within conn nd supp (l.length-1) (by omega)
  refine ⟨t,List.mem_flatMap.mpr ⟨l.length-1,List.mem_range.mpr (by omega),mem⟩,
    p,state_eq head ?_⟩
  intro q
  exact (supp q).trans (equal_support nt sub (by omega) q)

end Langton.Exclusion
