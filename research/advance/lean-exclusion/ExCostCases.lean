import ExCostTrace

/-! Alternatives after the two score checks. An ordinary strip may have
    unbounded onset. It is kept below the five-window cap. Only explicit
    isolated boards can exceed the cap outside the eighteen half-lines. -/

namespace Langton.Exclusion.Cost

def Isolated (s : State) (f g : Nat) : Prop :=
  ∃ z ∈ hot, s = seed z.1 ∧ f = z.2.1 ∧ g = z.2.2

structure Facts (box : Bool) (s : State) (e f g : Nat) : Prop extends End s e f g where
  fiveMax : f ≤ 8630
  tenMax : g ≤ 173750
  large : 8011 < f → bounded s ∧ e ≤ limit ∧ Isolated s f g
  compare : box → rival f g ∨ (280 ≤ f ∧ f < 288 ∧ g+5463 = 47*f ∧ s = seed (winner f))

def Good (box : Bool) (s : State) : Prop := ∃ e f g, Facts box s e f g

theorem Good.weaken {s a b} (ok : Good a s) (weak : b = true → a = true) : Good b s := by
  obtain ⟨e,f,g,k⟩ := ok
  exact ⟨e,f,g,k.toEnd,k.fiveMax,k.tenMax,k.large,fun h => k.compare (weak h)⟩

theorem Accepted.good {box cells} (a : Accepted box cells) : Good box (seed cells) := by
  obtain ⟨f,g,⟨sites,e,le,run⟩,test⟩ := a
  simp only [accept,Bool.and_eq_true,decide_eq_true_eq,Bool.or_eq_true,
      Bool.not_eq_true',beq_iff_eq,List.contains_iff_mem] at test
  refine ⟨e,f,g,run,test.1.1.1,test.1.1.2,?_,?_⟩
  · intro high
    have hotEntry := test.1.2.resolve_left (Nat.not_le_of_lt high)
    exact ⟨sites,le,(cells,f,g),hotEntry,rfl,rfl,rfl⟩
  · intro sq
    rcases test.2 with (no | yes) | ⟨⟨lo,hi,eq⟩,shape⟩
    · rw [sq] at no; contradiction
    · exact Or.inl yes
    · exact Or.inr ⟨lo,hi,eq,congrArg seed shape⟩

theorem Paid.good {s f g box} (payment : Paid s f g)
    (test : permittedPair box (f,g)) : Good box s := by
  obtain ⟨e,stop,t,u⟩ := payment
  have totals := raw s e
  have caps := padding s (min e 9)
  simp only [permittedPair,Bool.and_eq_true,Bool.or_eq_true,Bool.not_eq_true',
    decide_eq_true_eq] at test
  refine ⟨e,_,_,stop.result,by omega,by omega,fun high => False.elim (by omega),?_⟩
  intro sq
  have compare := test.2.resolve_left (by simp [sq])
  left
  rw [rival,decide_eq_true_eq]
  split <;> omega

theorem pass_some {box : Bool} {z : Option (Nat × Nat)} (run : pass box z) :
    ∃ f g, z = some (f,g) ∧ permittedPair box (f,g) := by
  unfold pass at run
  cases z with
  | none => contradiction
  | some pair => exact ⟨pair.1,pair.2,rfl,run⟩

theorem bridge_sound {box cells} (done : bridge box cells) (k : Nat) :
    Good box (Mark.shiftSeed k (seed cells)) := by
  rw [bridge,Bool.or_eq_true] at done
  rcases done with a | b
  · obtain ⟨f,g,eq,ok⟩ := pass_some a
    exact (primary_sound eq k).good ok
  · obtain ⟨c,_,pass⟩ := List.any_eq_true.mp b
    obtain ⟨f,g,eq,ok⟩ := pass_some pass
    exact (alternate_sound eq k).good ok

theorem retry_sound {box cells} (done : retry box cells) : Good box (seed cells) := by
  unfold retry at done
  cases eq : single cells with
  | none => rw [eq] at done; contradiction
  | some pair =>
    rw [eq] at done
    exact Accepted.good ⟨pair.1,pair.2,single_sound eq,done⟩

theorem along_sound {s box i p} (ok : along s box i p) (k : Nat) :
    Good box (seed (translates s (later p k))) := by
  induction i generalizing p k with
  | zero => contradiction
  | succ i ih =>
    rw [along,Bool.or_eq_true] at ok
    rcases ok with yes | more
    · rw [shift_seed]
      exact bridge_sound yes k
    · obtain ⟨first,next⟩ := (Bool.and_eq_true _ _).mp more
      cases k with
      | zero => rw [show later p 0 = p by simp [later]]; exact retry_sound first
      | succ k => rw [←later_add]; exact ih next k

theorem same_counts {s t : State} (eq : ∀ i, bit (run i s) = bit (run i t)) (r n : Nat) :
    Motif.defects s r n = Motif.defects t r n := by
  have same : Motif.missing s r = Motif.missing t r := by
    funext i
    simp only [Motif.missing,Motif.block,eq]
  rw [Motif.defects,Motif.defects,same]

structure Census : Prop where
  finite : catalogue.all near = true
  boundary : catalogue.all rays = true
  blank : single [] = some (199,4542)

theorem Census.inactive (h : Census) {s : Shape} {box : Bool}
    (away : ∀ t, (seed s).tape (blankPos t) = false) : Good box (seed s) := by
  obtain ⟨e,_,ok⟩ := (single_sound h.blank).endAt
  have eq : ∀ i, bit (run i (seed s)) = bit (run i (seed [])) :=
    unchanged (t:=allWhite) (s:=seed s) rfl away
  have tail : StandardFrom (seed s) e := by
    obtain ⟨p,std⟩ := ok.standard
    exact ⟨p,fun i => (eq _).trans (std i)⟩
  exact ⟨e,199,4542,⟨tail,(same_counts eq 5 e).trans ok.five,
    (same_counts eq 10 e).trans ok.ten⟩,by decide,by decide,by omega,fun _ => Or.inl (by decide)⟩

theorem active {s : Shape} (ok : nonnegative s) {p : Site} {t : Nat}
    (hit : (seed (translates s p)).tape (blankPos t) = true) :
    p ∈ direct s ∨ ∃ b ∈ boundary s, ∃ j, p = later b j := by
  obtain ⟨q,hq,e⟩ := List.mem_map.mp (seed_support hit)
  have diff : p = minus (blankPos t) q := by rw [←e]; simp [minus,plus]
  by_cases early : t < horizon
  · have mem : p ∈ anchors s := diff.symm ▸ anchors_mem (before_mem early) hq
    by_cases small : level p < frontier
    · left; rw [direct,mem_distinct]
      exact List.mem_filter.mpr ⟨mem,decide_eq_true small⟩
    · right
      simpa only [show later p 0 = p by simp [later]] using as_front mem (Int.le_of_not_gt small) 0
  · right
    obtain ⟨z,hz,here,j,loc⟩ := distant (Nat.le_of_not_gt early)
    have v : 0 ≤ q.1+q.2 := of_decide_eq_true (List.all_eq_true.mp ok _ hq)
    have eq : p = later (minus z q) j := by
      rw [diff,loc]
      apply Prod.ext <;> simp only [later,minus] <;> omega
    rw [eq]
    exact as_front (anchors_mem hz hq) (by unfold level minus at *; omega) j

theorem Census.classify (h : Census) {s : Shape} (mem : s ∈ catalogue) (p : Site) :
    Good (square s) (seed (translates s p)) ∨ Flagged (seed (translates s p)) := by
  have clear := List.all_eq_true.mp h.boundary s mem
  obtain ⟨sign,verified⟩ := (Bool.and_eq_true _ _).mp clear
  by_cases away : ∀ t, (seed (translates s p)).tape (blankPos t) = false
  · exact Or.inl (h.inactive away)
  obtain ⟨t,hit⟩ := Classical.not_forall.mp away
  rw [Bool.not_eq_false] at hit
  rcases active sign hit with localPart | ⟨b,hb,k,rfl⟩
  · exact Or.inl (near_sound (List.all_eq_true.mp h.finite s mem) _ localPart).good
  · rcases (Bool.or_eq_true _ _).mp (List.all_eq_true.mp verified b hb) with named | ordinary
    · exact Or.inr ⟨(s,b),List.contains_iff_mem.mp named,k,rfl⟩
    · exact Or.inl (along_sound ordinary k)

theorem Census.domain (h : Census) {s : State} (head : s.head = origin) (dom : Domain s) :
    Good false s ∨ Flagged s := by
  rcases domain_cover head dom with rfl | ⟨t,mem,p,rfl⟩
  · exact Or.inl (h.inactive (fun _ => rfl))
  · exact (h.classify mem p).imp_left (fun done => done.weaken (by simp))

theorem sub {s t : Shape} (mem : s ∈ subsets t) : s ⊆ t := by
  induction t generalizing s with
  | nil => simp [subsets] at mem; exact mem ▸ List.Subset.refl _
  | cons p t ih =>
    rw [subsets,List.mem_append] at mem
    rcases mem with kept | more
    · exact List.Subset.trans (ih kept) (List.subset_cons_of_subset _ (List.Subset.refl _))
    · obtain ⟨x,hx,rfl⟩ := List.mem_map.mp more
      exact List.cons_subset_cons p (ih hx)

theorem Census.box (h : Census) {s : State} (head : s.head = origin)
    {b : Site} (inside : InRectangle s b 4 4) : Good true s ∨ Flagged s := by
  rcases rectangle_cover (w:=4) (h:=4) head inside with rfl | ⟨t,mem,p,rfl⟩
  · exact Or.inl (h.inactive (fun _ => rfl))
  · have sq : square t = true := List.all_eq_true.mpr fun q hq =>
      decide_eq_true ((grid_iff 4 4 q).mp (sub (List.mem_filter.mp mem).1 hq))
    rw [←sq]
    exact h.classify (box_mem (by decide) mem) p

end Langton.Exclusion.Cost
