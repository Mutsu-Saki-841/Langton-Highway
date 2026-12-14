import JointClockRays

/-! Direct placements of radius at least 29 use the first 182
    charges and the earlier unshifted guard. At smaller radii the
    dedicated pass checks the sharper estimate directly. -/

namespace Langton.Exclusion.Radius.Joint.Clock
open Motif Fast

def Guarded (s : Shape) (p : Site) : Prop :=
  obstacle s p ∨ ∀ e, Onset (boardAt s p) e → 20*e < 6003676+2434*radius p

theorem strong_batch {s : Shape} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : Plus.batch s ps j a) : ∀ p ∈ ps, Guarded s p := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [Plus.batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,stop,fees⟩ := Plus.tryBoard_sound safe low high found
      obtain ⟨ok,rest⟩ := (Bool.and_eq_true _ _).mp done
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · have check := (Plus.test_ok (z:=z) stop fees ok).1
        rcases check with bound|⟨_,equal⟩
        · right
          intro e time
          have le := time.2 _ stop.read.standard
          have := of_decide_eq_true bound
          omega
        · simp only [Menu.realizes,Bool.and_eq_true,beq_iff_eq] at equal
          exact Or.inl ⟨equal.2,equal.1.symm⟩
      · split at rest
        · exact ih (j:=1) virgin (by decide) (by decide) rest q hq
        · exact ih (j:=j+1) next (by omega) (by omega) rest q hq

theorem guarded (ok : Plus.Extended) {s p} (shape : s ∈ shapes4) (site : p ∈ direct s) :
    Guarded s p := by
  have test : Plus.near s := List.all_eq_true.mp ok.near4 _ shape
  exact strong_batch (s:=s) (ps:=direct s) (j:=1) virgin (by decide) (by decide) test p site

theorem normal (ok : Tests) (start : disks) {s p} (shape : s ∈ shapes4)
    (member : p ∈ direct s) (large : 29 ≤ radius p) : Below (boardAt s p) p := by
  intro e f time paid
  have price := (distant_price start shape paid).1 large
  have lower := ceiling_long f (radius p)
  have trigger := qualified (Joint.near_sound
    (List.all_eq_true.mp ok.scope.early s shape) p member) f paid
  unfold y at lower
  unfold error
  rcases trigger with enough|small
  · rcases guarded ok.scope.area shape member with ⟨rfl,rfl⟩|regular
    · have eq : e = 320197 := onset_unique _ _ _ time (Plus.target_onset ok.bounds.times)
      rw [show radius (-92,-75) = 92 by decide] at enough lower ⊢
      omega
    · have h := regular e time
      omega
  · have h := small _ e (full_count time (Nat.le_refl _))
    omega

theorem quick (ok : Tests) (j : Fin 17) (k : Nat) :
    Below (Short.seed j (offset j+k)) (later (shortCase j).2 k) := by
  intro e f time paid
  have first := Short.exact_all j (offset j+k)
  have early := time.2 _ first.1
  rw [Short.E] at early
  obtain ⟨a,b,room,small⟩ := short_anchor j
  obtain ⟨z,h⟩ := ok.families.records j
  have cost := count_unique _ _ _ _ paid (h.five ok.scope.area.base.short _)
  rw [anchor_step a b]
  have le := ceiling_short f (radius (shortCase j).2 + 2*k)
  unfold x at le
  unfold error; omega

theorem deep (ok : Law.LongChecked) (n : Nat) :
    Below (Deep.seed n) (Deep.boxAnchor n) := by
  intro e f time paid
  have early : e ≤ Law.time n := time.2 _ (Deep.exact_all _).1
  have table : ∀ j : Fin 10, Law.time j.val ≤ 180588 := by decide +kernel
  have size := table ⟨n%10,by omega⟩
  dsimp only at size
  have bound : Law.time (n%10)+n/10*6912=Law.time n := by
    rw [←Law.time_step,show n%10+n/10*10=n by omega]
  have cost := deep_value ok n 5 paid
  rw [Law.price_narrow _ (by decide) (by decide),Law.value,
    show Law.gain 5=63 by decide] at cost
  rw [deep_radius]
  have le := ceiling_long f (146+2*n)
  unfold y at le
  unfold error; omega

structure Verified : Prop where
  base : Tests
  centre : Inner
  starts : disks

theorem Verified.exception (ok : Verified) {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    Key s p ∨ Below (boardAt s p) p := by
  rcases Plus.first_hit (coordinates shape) p with untouched|close|⟨b,hb,k,rfl⟩
  · right
    intro e f time _
    have std : StandardFrom (boardAt s p) 9977 := by
      refine ⟨0,?_⟩
      intro i
      rw [Nat.zero_add]
      exact (unchanged (t:=allWhite) (s:=boardAt s p) rfl untouched _).trans (White.reads i)
    have := time.2 _ std
    unfold error; omega
  · by_cases small : radius p < 29
    · rcases inner_ok ok.centre shape close small with key|test
      · exact Or.inl key
      · right
        exact fun e f time paid => Nat.lt_of_lt_of_le (test e f time paid)
          (Nat.add_le_add_left (ceiling_long ..) _)
    exact Or.inr (normal ok.base ok.starts shape close (by omega))
  · right
    have run := List.all_eq_true.mp (List.all_eq_true.mp ok.base.scope.waves s shape) b hb
    rw [Bool.or_eq_true] at run
    rcases run with copy|ordinary
    · rw [List.contains_iff_mem,special_iff] at copy
      rcases copy with ⟨j,eq⟩|eq
      · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq.symm
        change Below (boardAt (shortCase j).1 (later (shortCase j).2 k)) (later (shortCase j).2 k)
        rw [boardAt,short_eq]
        exact quick ok.base j k
      · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
        change Below (boardAt champion (later deepCase.2 k)) (later deepCase.2 k)
        rw [deep_front]
        rw [deep_at]
        exact deep ok.base.scope.area.base.long _
    exact along_sound ok.starts shape (boundary_far hb) ordinary k

end Langton.Exclusion.Radius.Joint.Clock
