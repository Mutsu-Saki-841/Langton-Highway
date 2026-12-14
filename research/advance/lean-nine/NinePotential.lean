import NinePotentialBoard

/-! A certificate for the finite set of local triples yields a strictly
decreasing natural number on actual finite-support marked states. -/
namespace Langton.Nine.Global
open Entry Windows Guard Thirteen
set_option maxRecDepth 30000
set_option maxHeartbeats 5000000

def weight (s : State) (x y : Token) : Point → Int :=
  world (parity (Frame.current s)) (run mark.length s).tape
    (run (mark ++ tok x).length s).tape (run (mark ++ tok x ++ tok y).length s).tape

theorem small_weight (s : State) (x y : Token) (fin : FiniteInk s) :
    Small (weight s x y) :=
  small_world _ _ _ _ (finiteRun fin _) (finiteRun fin _)

theorem shift_weight (s : State) (x y z : Token) :
    weight (run (tok x).length s) y z =
    world (parity (Frame.current s)) (run (mark ++ tok x).length s).tape
    (run (mark ++ tok x ++ tok y).length s).tape
    (run (mark ++ tok x ++ tok y ++ tok z).length s).tape := by
  unfold weight
  rw [parity_run,← run_split,← run_split,← run_split]
  simp only [List.length_append]
  rw [show (tok x).length + (mark.length + (tok y).length + (tok z).length) =
      mark.length + (tok x).length + (tok y).length + (tok z).length by omega,
      show (tok x).length + (mark.length + (tok y).length) =
      mark.length + (tok x).length + (tok y).length by omega,
      Nat.add_comm (tok x).length mark.length]

def diff (s : State) (x y z : Token) (p : Point) : Int :=
  let B := view (Frame.current s) s.tape
  let A := stamp (history mark) B
  let D := stamp (history (mark ++ tok x)) B
  let E := stamp (history (mark ++ tok x ++ tok y)) B
  let F := stamp (history (mark ++ tok x ++ tok y ++ tok z)) B
  patch D E F p - patch A D E p

theorem diff_true {s : State} {x y z : Token}
    (valid : Block s (mark ++ tok x ++ tok y ++ tok z)) (p : Point) :
    weight (run (tok x).length s) y z (corner (Frame.current s) p) -
    weight s x y (corner (Frame.current s) p) = diff s x y z p := by
  have h₂ := ((blockAppend _ _ _).mp valid).1
  have h₁ := ((blockAppend _ _ _).mp h₂).1
  have h₀ := ((blockAppend _ _ _).mp h₁).1
  rw [shift_weight]
  simp only [diff,weight,local_world,real _ _ valid,real _ _ h₂,real _ _ h₁,real _ _ h₀]

theorem diff_zero {s : State} {x y z : Token} (p : Point)
    (no : p ∉ anchors (history (mark ++ tok x ++ tok y ++ tok z))) :
    diff s x y z p = 0 := by
  obtain ⟨l,e⟩ := history_app mark (tok x)
  obtain ⟨t,d⟩ := history_app (mark ++ tok x) (tok y)
  obtain ⟨u,c⟩ := history_app (mark ++ tok x ++ tok y) (tok z)
  unfold diff
  apply unchanged _ p _ _ _ _ _ _ _ no
  · intro a ha; rw [c,d,e]; simp [ha]
  · intro a ha; rw [c,d]; simp [ha]
  · intro a ha; rw [c]; exact List.mem_append.mpr (.inl ha)

theorem global_change {s : State} {x y z : Token} (fin : FiniteInk s)
    (valid : Block s (mark ++ tok x ++ tok y ++ tok z)) :
    total (weight (run (tok x).length s) y z) - total (weight s x y) =
    ((anchors (history (mark ++ tok x ++ tok y ++ tok z))).map (diff s x y z)).sum := by
  let l := anchors (history (mark ++ tok x ++ tok y ++ tok z))
  let f := Frame.current s
  have nd : l.Nodup := clean _
  have sub : Covers (fun a => weight (run (tok x).length s) y z a -
      weight s x y a) (l.map (corner f)) := by
    intro a ha
    obtain ⟨p,rfl⟩ := corner_surj f a
    have no : p ∉ l := fun e => ha (List.mem_map.mpr ⟨p,e,rfl⟩)
    exact (diff_true valid p).trans (diff_zero p no)
  rw [subtract (small_weight _ _ _ fin) (small_weight _ _ _ (finiteRun fin _))
        (distinctMap nd (corner f) (corner_inj f)) sub, List.map_map]
  exact congrArg List.sum (List.map_congr_left fun p _ => diff_true valid p)

noncomputable def counter (s : State) (x y : Token) : Nat :=
  (total (weight s x y) + 4164 - rank9 x y).toNat

theorem rank_bound (x y : Token) : rank9 x y ≤ 4164 := by
  cases x <;> cases y <;> decide

theorem nonnegative (s : State) (x y : Token) : 0 ≤ total (weight s x y) := by
  apply total_nonneg
  intro p
  exact Int.natCast_nonneg _

theorem decreases (localProof : LocalCertificate) : Descent := by
  refine ⟨counter,?_⟩
  intro s x y z fin good valid
  have edge := localProof x y z (view (Frame.current s) s.tape) good (historyFits valid)
  change ((anchors (history (mark ++ tok x ++ tok y ++ tok z))).map
    (diff s x y z)).sum + 1 ≤ rank9 y z - rank9 x y at edge
  rw [← global_change fin valid] at edge
  have := nonnegative (run (tok x).length s) y z
  have := rank_bound y z
  unfold counter
  omega

#print axioms decreases

end Langton.Nine.Global
