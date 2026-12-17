import Ant
/-! An actual finite pair of matching record prefixes suffices to pump,
provided that there was room for the entire period on the white side. -/
set_option autoImplicit false
namespace Langton.Records.Path
variable (g : Path)

theorem observe {a b n : Nat} (hd : g.d a = g.d b)
    (ht : ∀ i, i < n → (g.demand a (a+i) ↔ g.demand b (b+i))) :
    (∀ i, i ≤ n → g.aligned a b i) ∧
    (∀ i, i < n → g.read (a+i) = g.read (b+i)) := by
  induction n with
  | zero =>
    exact ⟨fun i hi => by rw [show i = 0 by omega]; exact g.aligned_zero a b hd,
           fun _ hi => by omega⟩
  | succ n ih =>
    have ⟨s, r⟩ := ih fun i hi => ht i (by omega)
    have rr := g.demand_match s r (ht n (by omega))
    constructor
    · intro i hi
      by_cases h : i ≤ n
      · exact s i h
      · rw [show i = n+1 by omega]
        exact g.aligned_step (s n (by omega)) rr
    · intro i hi
      by_cases h : i < n
      · exact r i h
      · rw [show i = n by omega]; exact rr

theorem pump {t u w : Nat} (rt : g.Record t) (ru : g.Record u)
    (tu : t < u) (uw : u ≤ w)
    (room : g.x u + ((u : Int) - t) ≤ g.x w)
    (matchR : ∀ i, u+i < w → g.read (t+i) = g.read (u+i)) :
    g.tail := by
  have rise := ru.high _ tu
  have seq : ∀ n : Nat, g.aligned t u n ∧
      (w ≤ u+n → g.x t ≤ g.x (t+n)) ∧ g.read (t+n) = g.read (u+n) := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      have same : ∀ i, i ≤ n → g.aligned t u i := by
        intro i hi
        cases i with
        | zero => exact g.aligned_zero t u (rt.east.trans ru.east.symm)
        | succ j =>
          have r := ih j (by omega)
          exact g.aligned_step r.1 r.2.2
      have loc : w ≤ u+n → g.x t ≤ g.x (t+n) := by
        intro hw
        by_cases hn : t+n ≤ w
        · have := g.lip _ _ hn
          omega
        · let k := t+n-u
          have e : u+k = t+n := by dsimp [k]; omega
          have hk : k < n := by dsimp [k]; omega
          have a := (ih k hk).1.2.1
          rw [e] at a
          have b := (ih k hk).2.1 (by omega)
          omega
      refine ⟨same n (by omega), loc, ?_⟩
      by_cases h : u+n < w
      · exact matchR _ h
      · have ax := (same n (by omega)).2.1
        have lo := loc (by omega)
        apply g.match_from (k:=0) (Nat.zero_le _) same
        rw [Nat.add_zero, Nat.add_zero, rt.clean _ _ lo, ru.clean _ _ (by omega)]
  refine ⟨t, u-t, by omega, g.x u - g.x t, g.y u - g.y t, Or.inl (by omega), ?_⟩
  intro i hi
  obtain ⟨⟨d,x,y⟩,_,r⟩ := seq (i-t)
  rw [show t+(i-t) = i by omega, show u+(i-t) = i+(u-t) by omega] at d x y r
  exact ⟨by omega, by omega, d.symm, r.symm⟩

/-- The two black-demand tables may be taken earlier, at the same time lag. -/
theorem pump_of_keys {t u w a b e : Nat} (rt : g.Record t) (ru : g.Record u)
    (tu : t < u) (uw : u ≤ w) (we : w ≤ e)
    (room : g.x u + ((u : Int) - t) ≤ g.x w)
    (at0 : a ≤ t) (bu : b ≤ u) (lag : t-a = u-b)
    (hd : g.d a = g.d b)
    (ht : ∀ i, b+i < e → (g.demand a (a+i) ↔ g.demand b (b+i))) :
    g.tail := by
  have s := (g.observe (n:=e-b) hd (fun i h => ht i (by omega))).2
  apply g.pump rt ru tu uw room
  intro i hi
  have q := s (u-b+i) (by omega)
  rwa [show a+(u-b+i) = t+i by omega, show b+(u-b+i) = u+i by omega] at q

end Langton.Records.Path
