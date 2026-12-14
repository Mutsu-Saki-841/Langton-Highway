import ExCostNear
import ExCostRays
import MainCostWitness

/-! Closed statements for the supplementary cost campaign. We do not
    import the original 334 classification checks or assume their output.
    Ordinary positions are independently checked here with both counters.
    The sharp upper envelope uses the published positive certificates. -/

namespace Langton.Exclusion.Cost

theorem census : Census := ⟨ExCostNear_ok,ExCostRays_ok,blank_ok⟩

/-- For the entire union of domains. E is the earliest start of a
    standard infinite tail. Sites are initial black cells. The witness
    is in a translated 4 by 4 box and attains all four bounds. -/
theorem joint_extrema (f : Nat) (large : 8012 ≤ f) :
    (∀ s : State, s.head = origin → Domain s → Five s f → ∃ e g, Envelope s e f g) ∧
    let s := seed (winner f)
    let b : Site := (425-2*(f:Int),454-2*(f:Int))
    let q := plus b (0,1)
    s.head = origin ∧ InRectangle s b 4 4 ∧ Flagged s ∧ TightCorner s b ∧ s.tape q = true ∧
    Values s (220*f-37653) f (47*f-5463) ∧
    radius b = radius q ∧ radius q+425 = 2*f ∧ distance q+880 = 4*f := by
  refine ⟨fun _ head dom given => census.four head dom given large,?_⟩
  have best := champion f (by omega)
  exact ⟨rfl,box_of_mask _ _,best.2.2⟩

theorem ordinary {s : State} (head : s.head = origin) (dom : Domain s) (off : ¬Flagged s) :
    ∃ e f g, Values s e f g ∧ f ≤ 8630 ∧ g ≤ 173750 ∧
      (8012 ≤ f → e ≤ limit ∧ Isolated s f g) :=
  census.off_rays head dom off

theorem six_only (s : State) (f g : Nat) :
    (s.head = origin ∧ Domain s ∧ ¬Flagged s ∧ 8012 ≤ f ∧ Five s f ∧ Ten s g)
      ↔ Isolated s f g :=
  census.six_iff hot_ok s f g

theorem square_five_only (s : State) (f g : Nat) :
    (s.head = origin ∧ (∃ p, InRectangle s p 4 4) ∧ ¬Flagged s ∧ 8012 ≤ f ∧
       Five s f ∧ Ten s g)
      ↔ ∃ z ∈ hot.take 5, s = seed z.1 ∧ f = z.2.1 ∧ g = z.2.2 :=
  census.five_square hot_ok s f g

theorem large_cases {s : State} (head : s.head = origin)
    (dom : Domain s) {f : Nat} (given : Five s f) (large : 8012 ≤ f) :
    Flagged s ∨ ∃ g, Isolated s f g :=
  census.large_cases head dom given large

theorem only_rays {s : State} (head : s.head = origin)
    (dom : Domain s) {f : Nat} (given : Five s f) (large : 8631 ≤ f) : Flagged s :=
  census.only_rays head dom given large

theorem square_max_exact {s : State} (head : s.head = origin)
    {b : Site} (rect : InRectangle s b 4 4) {f : Nat} (given : Five s f) (lo : 280 ≤ f) :
    ∃ g, Ten s g ∧ g + 5463 ≤ 47*f ∧ (g + 5463 = 47*f → s = seed (winner f)) :=
  census.exact head rect given lo

theorem square_max_at_most {s : State} (head : s.head = origin)
    {b : Site} (rect : InRectangle s b 4 4) {f : Nat} (given : Five s f)
    {B : Nat} (le : f ≤ B) (lo : 281 ≤ B) :
    ∃ g, Ten s g ∧ g+5463 ≤ 47*B ∧ (g+5463 = 47*B → f = B ∧ s = seed (winner B)) :=
  census.atMost head rect given le lo

theorem domain_max_at_most {s : State} (head : s.head = origin)
    (dom : Domain s) {f : Nat} (given : Five s f) {B : Nat} (le : f ≤ B) (lo : 3814 ≤ B) :
    ∃ g, Ten s g ∧ g+5463 ≤ 47*B ∧ (g+5463 = 47*B → f = B ∧ s = seed (winner B)) :=
  census.generalTen head dom given le lo

theorem timed_isolates (s : State) (e f g : Nat) :
    (s.head = origin ∧ Domain s ∧ ¬Flagged s ∧ 8012 ≤ f ∧ Values s e f g)
      ↔ ∃ z ∈ schedule, s = seed z.1.1 ∧ e = z.2.1 ∧ f = z.1.2.1 ∧ g = z.1.2.2 :=
  census.six_times hot_ok schedule_ok s e f g

end Langton.Exclusion.Cost
