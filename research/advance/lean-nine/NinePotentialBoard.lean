import NinePotentialFrame

/-! Identify a normalized, stamped board with the real board after
a block. Also show that only finitely many global squares have weight. -/
namespace Langton.Nine.Global
open Entry Windows Guard Thirteen
set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

theorem probe_append (q : Point) (l t : Table) :
    probe q (l ++ t) = (probe q l).or (probe q t) := by
  induction l with
  | nil => rfl
  | cons v vs ih =>
    rcases v with ⟨p,b⟩
    simp only [List.cons_append,probe]
    split <;> simp [ih]

theorem stamp_append (l t : Table) (B : Tape) :
    stamp (l ++ t) B = stamp t (stamp l B) := by
  funext q
  simp only [stamp,List.reverse_append,probe_append]
  cases probe q t.reverse <;> rfl

theorem stamp_one {f : Frame} {s : State} {z : Point} {d : Nat} (pose : Pose f s z d) :
    stamp [(z,black s)] (view f s.tape) = view f (step s).tape := by
  funext q
  have eqv : f.place q = f.place z ↔ q = z := ⟨f.inj _ _,congrArg f.place⟩
  by_cases e : q = z <;>
    simp [stamp,view,probe,step,black,flip,pose.pos,eqv,e]

theorem stamp_trace (w : Word) (s : State) (f : Frame) (z : Point) (d : Nat)
    (pose : Pose f s z d) (valid : Block s w) :
    stamp (trace z d w) (view f s.tape) = view f (run w.length s).tape := by
  induction w generalizing s z d with
  | nil => rfl
  | cons b w ih =>
    obtain ⟨rfl,tail⟩ := (blockCons _ _ _).mp valid
    change stamp ([(z,black s)] ++ trace (nextPos z d (black s)) (turn d (black s)) w)
      (view f s.tape) = view f (run w.length (step s)).tape
    rw [stamp_append,stamp_one pose]
    exact ih (step s) _ _ (nextPose pose) tail

theorem real (w : Word) (s : State) (valid : Block s w) :
    stamp (history w) (view (Frame.current s) s.tape) =
      view (Frame.current s) (run w.length s).tape :=
  stamp_trace _ _ _ _ _ (startPose s) valid

theorem history_app (u v : Word) :
    ∃ l, history (u ++ v) = history u ++ l := by
  suffices ∀ z d, ∃ l, trace z d (u ++ v) = trace z d u ++ l from this (0,0) 0
  induction u with
  | nil => intro z d; exact ⟨_,rfl⟩
  | cons b w ih =>
    intro z d
    obtain ⟨l,eq⟩ := ih (nextPos z d b) (turn d b)
    exact ⟨l,by simp only [List.cons_append,trace,eq]⟩

theorem sample_eq (U V : Tape) (p : Point) (agree : ∀ q, p ∈ corners q → U q = V q) :
    sample U p = sample V p := by
  unfold sample
  congr 1 <;> apply agree <;> simp [corners] <;> omega

theorem no_sample (B : Tape) (l H : Table) (p : Point)
    (sub : ∀ z ∈ l, z ∈ H) (unused : p ∉ anchors H) :
    sample (stamp l B) p = sample B p := by
  apply sample_eq
  intro q hq
  have avoid : ∀ b, (q,b) ∉ l.reverse := by
    intro b mem
    apply unused
    exact List.mem_eraseDups.mpr (List.mem_flatMap.mpr
      ⟨(q,b),sub _ (List.mem_reverse.mp mem),hq⟩)
  have miss : ∀ t : Table, (∀ b, (q,b) ∉ t) → probe q t = none := by
    intro t
    induction t with
    | nil => simp [probe]
    | cons a t ih =>
      rcases a with ⟨z,c⟩
      intro no
      have ne : q ≠ z := by
        intro e
        exact no c (by simp [e])
      simp [probe,ne,ih (fun b h => no b (List.mem_cons.mpr (.inr h)))]
  simp only [stamp, miss _ avoid]

theorem unchanged (B : Tape) (p : Point) (U V W H : Table)
    (a : ∀ z ∈ U, z ∈ H) (b : ∀ z ∈ V, z ∈ H) (c : ∀ z ∈ W, z ∈ H)
    (h : p ∉ anchors H) :
    patch (stamp V B) (stamp W B) (stamp H B) p -
    patch (stamp U B) (stamp V B) (stamp W B) p = 0 := by
  simp only [patch,no_sample B _ H p a h,no_sample B _ H p b h,no_sample B _ H p c h,
    no_sample B H H p (fun _ e => e) h,Int.sub_self]

theorem small_world (s t : State) (W : Tape) (k : Int)
    (a : FiniteInk s) (b : FiniteInk t) : Small (world k s.tape t.tape W) := by
  obtain ⟨l,cl⟩ := a
  obtain ⟨u,cu⟩ := b
  refine ⟨((l ++ u).flatMap corners).eraseDups,clean _,?_⟩
  intro p outside
  have miss (q : Point) (m : p ∈ corners q) : q ∉ l ++ u :=
    fun h => outside (List.mem_eraseDups.mpr (List.mem_flatMap.mpr ⟨q,h,m⟩))
  let blank : Tape := fun _ => false
  have e : sample s.tape p = sample blank p := by
    apply sample_eq
    intro q m
    exact Bool.eq_false_iff.mpr (fun h => miss q m (List.mem_append.mpr (.inl (cl q h))))
  have d : sample t.tape p = sample blank p := by
    apply sample_eq
    intro q m
    exact Bool.eq_false_iff.mpr (fun h => miss q m (List.mem_append.mpr (.inr (cu q h))))
  simp only [world,e,d,ite_self,worldValue]
  split <;> exact congrArg Int.ofNat rawValue_blank

end Langton.Nine.Global
