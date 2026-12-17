import Codes
/-! Collision-free keys in short time bins. -/
set_option autoImplicit false
namespace Langton.Records.Path
noncomputable section
open Classical

variable (g : Path)

/-- A low-cost cut at or shortly before the record. The cut may precede
the origin of the interval being counted. -/
def eligible (b h m t : Nat) : Prop :=
  g.Record t ∧ t < b ∧ ∃ u, u ≤ t ∧ t-u ≤ h ∧ g.cost u b ≤ m

def keyAt (b h t : Nat) (c : Key) : Prop :=
  ∃ u, u ≤ t ∧ t-u ≤ h ∧ t-u = c.1 ∧ g.d u = c.2.1 ∧
       g.represents u b c.2.2

def identified (b X r h m t : Nat) : Prop :=
  g.Record t ∧ t < b ∧ ∃ c ∈ allKeys X r h m, g.keyAt b h t c

def late (b X r h j t : Nat) : Prop :=
  g.eligible (min b (t + span X r j)) h j t

theorem keyed_or_late {b X r h m t : Nat}
    (px : 0 < X) (pr : 0 < r) (rh : h+1 ≤ r*r)
    (e : g.eligible b h m t) :
    g.identified b X r h m t ∨ ∃ j, j < m ∧ g.late b X r h j t := by
  obtain ⟨rt,lt,u,ut,lag,cm⟩ := e
  by_cases ok : ∀ j, j < m → j < g.cost u (min b (u+h+span X r j))
  · obtain ⟨w,hw,rep⟩ := g.finite_table px pr rh cm ok
    left
    refine ⟨rt,lt,(t-u,g.d u,w),?_,u,ut,lag,rfl,rfl,rep⟩
    apply List.mem_flatMap.mpr
    refine ⟨t-u, List.mem_range.mpr (by omega), List.mem_flatMap.mpr ?_⟩
    exact ⟨g.d u, by cases g.d u <;> simp, List.mem_map.mpr ⟨w,hw,rfl⟩⟩
  · right
    apply Classical.byContradiction
    intro hno
    apply ok
    intro j hj
    have hs := span_pos px pr j
    have sub := g.cost_mono (u:=u)
            (show min b (t+span X r j) ≤ min b (u+h+span X r j) by omega)
    apply Nat.lt_of_not_ge
    intro small
    exact hno ⟨j,hj,rt,by omega,u,ut,lag,by omega⟩

theorem maximal (n : Nat) :
    ∃ p, p ≤ n ∧ ∀ i, i ≤ n → g.x i ≤ g.x p := by
  induction n with
  | zero => exact ⟨0, by omega, fun i hi => by rw [show i=0 by omega]; omega⟩
  | succ n ih =>
    obtain ⟨p,hp,H⟩ := ih
    by_cases gt : g.x p < g.x (n+1)
    · refine ⟨n+1, by omega, ?_⟩
      intro i hi
      by_cases a : i ≤ n
      · have := H i a; omega
      · rw [show i=n+1 by omega]; omega
    · refine ⟨p,by omega,?_⟩
      intro i hi
      by_cases a : i ≤ n
      · exact H _ a
      · rw [show i=n+1 by omega]; omega

theorem collision {t u w b h : Nat} {c : Key} (rt : g.Record t) (ru : g.Record u)
    (lt : t < u) (uw : u ≤ w) (wb : w ≤ b)
    (room : g.x u + ((u : Int)-t) ≤ g.x w)
    (kt : g.keyAt b h t c) (ku : g.keyAt b h u c) :
    g.tail := by
  obtain ⟨s,st,_,a,d,h1⟩ := kt
  obtain ⟨v,vu,_,e,l,h2⟩ := ku
  apply g.pump_of_keys rt ru lt uw wb room st vu (a.trans e.symm) (d.trans l.symm)
  intro i hi
  have r := h1 i
  have r' := h2 i
  rw [and_iff_right (by omega : s+i < b)] at r
  rw [and_iff_right hi] at r'
  exact r.trans r'.symm

theorem count_identified {b X r a n h m W : Nat} (nt : ¬g.tail)
    (rh : h+1 ≤ r*r) (space : n ≤ X*W) :
    X * hits a n (g.identified b X r h m) ≤
      X*W + (4 * 2^m) * span X r m := by
  obtain ⟨p, pb, top⟩ := g.maximal b
  let edge := fun t => g.Record t ∧ t < b ∧ g.x p < g.x t + W
  let core := fun t => g.identified b X r h m t ∧ g.x t + W ≤ g.x p
  have he : hits a n edge ≤ W := by
    let R := fun (i t : Nat) => edge t ∧ g.x p - g.x t = (i : Int)
    have C : hits a n edge ≤ (List.range W).length * 1 := by
      apply hits_cover (List.range W) R
      · intro t ha ht et
        have ⟨_,hb,hx⟩ := et
        have := top t (by omega)
        exact ⟨(g.x p-g.x t).toNat,List.mem_range.mpr (by omega),et,by omega⟩
      · intro i _
        apply hits_unique
        rintro t u _ lt _ ⟨_,e1⟩ ⟨⟨recU,_,_⟩,e2⟩
        have := recU.high t lt
        omega
    simpa using C
  have hc : hits a n core ≤ X * (allKeys X r h m).length := by
    rw [← Nat.one_mul (hits a n core)]
    apply hits_blocks W X _ 1 space
    intro i hi
    rw [Nat.one_mul]
    let R := fun c t => core t ∧ g.keyAt b h t c
    have C : hits (a+i*W) W core ≤ (allKeys X r h m).length * 1 := by
      apply hits_cover _ R
      · rintro t ha ht cf
        obtain ⟨c,k,v⟩ := cf.1.2.2
        exact ⟨c,k,cf,v⟩
      · intro c _
        apply hits_unique
        rintro t u l lt cap ⟨⟨⟨rt,_,_⟩,_⟩,kt⟩ ⟨⟨⟨ru,ub,_⟩,x⟩,ku⟩
        have up : u ≤ p := by
          by_cases h' : p < u
          · have := ru.high p h'
            omega
          · omega
        exact nt (g.collision rt ru lt up pb (by omega) kt ku)
    simpa using C
  have C : hits a n (g.identified b X r h m) ≤ hits a n edge + hits a n core := by
    apply hits_union
    intro t _ _ e
    by_cases h' : g.x p < g.x t + W
    · exact Or.inl ⟨e.1,e.2.1,h'⟩
    · exact Or.inr ⟨e,by omega⟩
  have v := Nat.mul_le_mul_left X (Nat.le_trans C (Nat.add_le_add he hc))
  rw [Nat.mul_add] at v
  exact Nat.le_trans v (Nat.add_le_add_left (keys_size X r h m rh) _)

end
end Langton.Records.Path
