import EntryCheck

/-! Every true predecessor respects the reverse filter, including its
partial colour constraints. High black cells are never flipped by these
steps. The proofs need no feasibility assumption about other branches. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

structure Live (s : State) (k : Kind) (n : Nat) (f : Frame) (r : Cursor) : Prop where
  pose : Pose f s r.pos r.dir
  fits : Fits f s r.patch
  low : Low k.east r.patch r.score
  high : High s f k.east (k.high+2*n)
  word : Complete s (r.front ++ copies (tile k.east) n) (phaseAt k.east)

variable {s : State} {k : Kind} {n : Nat} {f : Frame} {r : Cursor}

theorem Live.head (h : Live s k n f r) :
    see 8 s = (r.front ++ tile k.east).take 8 := by
  obtain ⟨u,v⟩ := (completeAppend _ _ _ _).mp h.word
  rw [← seeTake s 8 (r.front.length+8) (by omega),see_split,u,spineHead v]
  rw [List.take_append,List.take_append (l₁:=r.front) (l₂:=tile k.east),
      List.take_take,Nat.min_eq_left (by omega)]

theorem Live.local12 (h : Live s k n f r) (test : testNode k r) : atStart s 12 := by
  have good : accept12 ((r.front ++ tile k.east).take 12) = true := test.1
  obtain ⟨u,v⟩ := (completeAppend _ _ _ _).mp h.word
  by_cases empty : r.front = []
  · rw [empty,List.nil_append] at good
    rw [empty,List.length_nil,run] at v
    cases n with
    | zero => exact ⟨phaseAt k.east,by unfold phaseAt; split <;> decide,
        fun i _ => spineZero v i⟩
    | succ n =>
      apply (gate12 s).mp
      rw [← seeTake s 12 (tile k.east).length (by rw [tileLength]; decide),(spineStep v).1]
      exact good
  · have pos : 0 < r.front.length := List.length_pos_iff.mpr empty
    apply (gate12 s).mp
    rw [← seeTake s 12 (r.front.length+11) (by omega),see_split,u,spine11 v,
        List.take_append,List.take_take,Nat.min_eq_left (by omega),← List.take_append]
    exact good

theorem Live.position (h : Live (step s) k n f r) : s.head.pos = f.place r.prev :=
  (prevPose h.pose).pos

theorem Live.noConflict (h : Live (step s) k n f r) :
    probe r.prev r.patch ≠ some (black s) := by
  intro e
  have q := h.fits _ _ e
  rw [← h.position] at q
  change flip s.head.pos s.tape s.head.pos = s.tape s.head.pos at q
  simp [flip] at q

theorem Live.allowed (h : Live (step s) k n f r) (legal : atStart s 9)
    (one : r.front = [] → k.locked = true → black s = true) :
    permits k r (black s) = true := by
  have window := accept_window legal
  change accept9 (black s :: see 8 (step s)) = true at window
  rw [h.head] at window
  rw [permits,Bool.and_eq_true,Bool.and_eq_true]
  refine ⟨⟨?_,window⟩,by simp [h.noConflict]⟩
  by_cases b : r.front = []
  · by_cases c : k.locked = true
    · simp [one b c]
    · simp [c]
  · simp [b]

theorem beforeUnchanged {p q : Point} (pos : s.head.pos = f.place p) (ne : q ≠ p) :
    s.tape (f.place q) = (step s).tape (f.place q) := by
  have e : f.place q ≠ f.place p := fun a => ne (f.inj _ _ a)
  simp [step,flip,pos,e]

theorem Live.beforeFits (h : Live (step s) k n f r) :
    Fits f s ((r.prev,black s)::r.patch) := by
  intro q b e
  rw [probe] at e
  split at e
  next same =>
    rw [same,← h.position,← Option.some.inj e]
    rfl
  next ne => exact (beforeUnchanged h.position ne).trans (h.fits q b e)

theorem Live.beforeHigh (h : Live (step s) k n f r) (low : heightAt k.east r.prev ≤ 1) :
    High s f k.east (k.high+2*n) := by
  obtain ⟨l,distinct,length,far⟩ := h.high
  refine ⟨l,distinct,length,?_⟩
  intro q hq
  obtain ⟨bound,ink⟩ := far q hq
  have ne : q ≠ r.prev := by intro e; rw [e] at bound; omega
  exact ⟨bound,(beforeUnchanged h.position ne).trans ink⟩

theorem Live.previous (h : Live (step s) k n f r) (small : heightAt k.east r.prev ≤ 1) :
    Live s k n f (r.before (black s)) :=
  ⟨prevPose h.pose,h.beforeFits,h.low.prepend _ _ small h.noConflict,
   h.beforeHigh small,(completeCons s _ _ _).mpr ⟨rfl,h.word⟩⟩

theorem Live.size (h : Live s k n f r) {m : Nat} (mass : Mass s m) :
    k.high+r.score+2*n ≤ m := by
  have e := massLower h.fits h.low h.high mass
  omega

theorem Peak.ofNode (h : Live s .a n f r) (hn : 1 ≤ n) {m : Nat}
    (eq : m = Kind.a.high+r.score+2*n)
    (tight : (Kind.a.high+r.score=9 ∧ r.front=C) ∨
      (Kind.a.high+r.score=10 ∧ r.front=Q) ∨
      (Kind.a.high+r.score=11 ∧ r.front=C++A) ∨
      (Kind.a.high+r.score=12 ∧ r.front=Q++A)) : Peak s m := by
  have w : Complete s (r.front ++ copies A n) 0 := h.word
  rcases tight with ⟨a,b⟩|⟨a,b⟩|⟨a,b⟩|⟨a,b⟩
  · rw [b] at w
    exact ⟨n,hn,.inl ⟨by omega,w⟩⟩
  · rw [b] at w
    exact ⟨n,hn,.inr ⟨by omega,w⟩⟩
  · rw [b,List.append_assoc] at w
    exact ⟨n+1,by omega,.inl ⟨by omega,w⟩⟩
  · rw [b,List.append_assoc] at w
    exact ⟨n+1,by omega,.inr ⟨by omega,w⟩⟩

theorem shiftedLatest (a n : Nat) (ha : 9 ≤ a) :
    latest (a+2*n) = latest a + 24*n := by
  unfold latest
  split <;> split <;> omega

theorem scoreAtLeast (k : Kind) (m : Nat) (h : 11 ≤ k.high+m+2*k.minimum) :
    9 ≤ k.high+m := by
  cases k <;> simp [Kind.minimum,Kind.high] at * <;> omega

theorem Live.stop (h : Live s k n f r) {m : Nat} (mass : Mass s m)
    (compat : k.compatible n) (test : testNode k r) : Limit s m (r.front.length+24*n) := by
  obtain ⟨valid,bound,eq⟩ := test.2
  have floor := scoreAtLeast _ _ valid
  have size := h.size mass
  have start := compatible_min compat
  have shift := shiftedLatest (k.high+r.score) n floor
  have base : 11 ≤ k.high+r.score+2*n := by omega
  by_cases same : m = k.high+r.score+2*n
  · rw [← same] at shift
    refine ⟨by omega,by omega,?_⟩
    intro reaches
    obtain ⟨rfl,w⟩ := eq (by omega)
    exact Peak.ofNode h compat same w
  · have strict := latestStrict base (show k.high+r.score+2*n < m by omega)
    exact ⟨by omega,by omega,by omega⟩

end Langton.Entry
