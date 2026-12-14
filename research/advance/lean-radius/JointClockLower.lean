import JointTime

/-! The lower-equality grid for the delay is the stabilized version
    of the finite-window grid. Only the saturated endpoint prices
    remain in the two tests. -/

namespace Langton.Exclusion.Radius.Joint.Clock
open Curves

def Ytime (R : Nat) := 174156+624*n R
def Utime (R : Nat) := 49799+220*m R

def Bottom (B R : Nat) :=
  ∃ K, 432 ≤ K ∧ B = 63*K+11 ∧ 20*K+4 ≤ R ∧ Ytime R ≤ H K ∧ Utime R ≤ H K

def Catalogue (K R : Nat) (s : Shape) (p : Site) :=
  DeepHit K s p ∨ (SixHit R s p ∧ Ytime R = H K) ∨
    (ShortHit R s p ∧ Utime R = H K)

theorem six_late {k r : Nat} (lo : 104*k+6416 ≤ r) : Y k r = 174156+624*k := by
  unfold Y; omega

theorem settled_endpoints (R : Nat) :
    Y (n R) (settle R) = Ytime R ∧ U (m R) (settle R) = Utime R := by
  constructor
  · exact six_late (by unfold n settle; omega)
  · unfold U Utime m settle; omega

theorem stabilized (B R : Nat) : centre B R (settle R) = ceiling B R :=
  centre_final (by unfold settle; omega) (by unfold settle; omega)

theorem equality (ok : Detailed) {B R e} (win : TimeBest B R e) :
    ceiling B R = 1260*e + lowerError ↔ Bottom B R := by
  have obs := (ok.basics.stable_opt (r:=settle R) (Nat.le_refl _)).mpr win
  rw [←stabilized,ok.equality (by unfold settle; omega) obs,
    Joint.Bottom,(settled_endpoints R).1,(settled_endpoints R).2,Bottom]
  constructor
  · rintro ⟨K,a,b,c,_,y,u⟩; exact ⟨K,a,b,c,y,u⟩
  · rintro ⟨K,a,b,c,y,u⟩; exact ⟨K,a,b,c,by unfold settle; omega,y,u⟩

theorem on_grid (ok : Detailed) {K B R : Nat} (large : 432 ≤ K)
    (budget : B=63*K+11) (room : 20*K+4 ≤ R)
    (ordinary : Ytime R ≤ H K) (fast : Utime R ≤ H K) :
    TimeBest B R (H K) ∧ ceiling B R = 1260*H K+lowerError ∧
      (∀ s p, timed B R s p (H K) ↔ Catalogue K R s p) := by
  have hit := settled_endpoints R
  have h := ok.on_grid (r:=settle R) large budget room
    (by unfold settle; omega) (by rwa [hit.1]) (by rwa [hit.2])
  rw [ok.basics.stable_opt (Nat.le_refl _),stabilized] at h
  refine ⟨h.1,h.2.1,?_⟩
  intro s p
  rw [←ok.basics.stabilizes (r:=settle R) (Nat.le_refl _),h.2.2,
    Joint.Catalogue,hit.1,hit.2,Catalogue]

theorem first (ok : Detailed) {B R e} (win : TimeBest B R e)
    (eq : ceiling B R = 1260*e + lowerError) : 27227 ≤ B ∧ 8644 ≤ R := by
  obtain ⟨K,a,b,c,_⟩ := (equality ok win).mp eq
  omega

theorem sharp (ok : Detailed) :
    TimeBest 27227 8644 2827912 ∧ ceiling 27227 8644 = 1260*2827912+lowerError ∧
    (∀ s p, timed 27227 8644 s p 2827912 ↔
        s = decoded 0x4238 ∧ p = (-7974,-7945)) := by
  have h := ok.minimum (r:=settle 8644) (K:=432) (by decide) (by decide)
  change Optimum 27227 8644 (settle 8644) 2827912 ∧
    centre 27227 8644 (settle 8644) = 1260*2827912+lowerError ∧
    (∀ s p, Point 27227 8644 (settle 8644) s p 2827912 ↔
      s = decoded 0x4238 ∧ p = (-7974,-7945)) at h
  simpa only [ok.basics.stable_opt (r:=settle 8644) (Nat.le_refl _),
    stabilized,ok.basics.stabilizes (r:=settle 8644) (Nat.le_refl _)] using h

end Langton.Exclusion.Radius.Joint.Clock
