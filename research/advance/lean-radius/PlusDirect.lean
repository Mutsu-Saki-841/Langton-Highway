import PlusRapid
import RadiusResults

/-! Read the numerical checks as bounds on infinite trajectories.
    A strict test is used whenever the placement may be copied. -/

namespace Langton.Exclusion.Radius.Plus
open Fast Motif

def Offer (t : State) (s : Shape) (p : Site) : Prop :=
  ∀ r, 6 ≤ r → r ≤ 10 → ∀ f u, Count 5 t f → Count r t u →
    Menu.permit false s p f r u = true

def Below (t : State) : Prop :=
  ∀ r, 6 ≤ r → r ≤ 10 → ∀ f u, Count 5 t f → Count r t u → u < Menu.best r f

def Barrier (t : State) (p : Site) : Prop :=
  ∀ r, 22 ≤ r → ∀ u, Count r t u →
    20*u < 6003676+2434*radius p+80*min r (52*radius p)

def Claim (s : Shape) (p : Site) : Prop :=
  Offer (boardAt s p) s p ∧ (Barrier (boardAt s p) p ∨ Menu.realizes s p rival)

def Room (t : State) (p : Site) : Prop := Below t ∧ Barrier t p

theorem Below.offer {t} (h : Below t) (s : Shape) (p : Site) : Offer t s p := by
  intro r lo hi f u a b
  exact (Bool.or_eq_true _ _).mpr (Or.inl (decide_eq_true (h r lo hi f u a b)))

theorem Room.claim {s p} (h : Room (boardAt s p) p) : Claim s p :=
  ⟨h.1.offer _ _,Or.inl h.2⟩

def Ready (t : State) (p : Site) : Prop :=
  Below t ∧ ∃ e, StandardFrom t e ∧ guard p e

theorem barrier_of_guard {t p e} (std : StandardFrom t e) (ok : guard p e) :
    Barrier t p := by
  intro r _ u paid
  rw [paid.eq std]
  have := length_le t r e
  have := of_decide_eq_true ok
  omega

theorem Ready.room {t p} (h : Ready t p) : Room t p := by
  obtain ⟨b,e,std,ok⟩ := h
  exact ⟨b,barrier_of_guard std ok⟩

theorem test_ok {strict s p t} {z : Receipt} (stopped : Cost.Stop t z.e)
    (fees : Billing t z.e z.f z.g z.i z.j z.l z.v) (done : test strict s p z) :
    (guard p z.e ∨ (strict = false ∧ Menu.realizes s p rival)) ∧
    ∀ r, 6 ≤ r → r ≤ 10 → ∀ f u, Count 5 t f → Count r t u →
      Menu.permit strict s p f r u = true := by
  simp only [test,Bool.and_eq_true,Bool.or_eq_true,Bool.not_eq_true',
    List.all_eq_true,decide_eq_true_eq] at done
  refine ⟨done.1.2,?_⟩
  intro r lo hi f u a b
  rw [a.eq stopped.read.standard,b.eq stopped.read.standard,
    receipt (z:=z) stopped fees done.1.1 (by decide : 5 ≤ 5) (by decide),
    receipt (z:=z) stopped fees done.1.1 (by omega : 5 ≤ r) hi]
  apply done.2
  simp only [List.mem_cons,List.not_mem_nil]
  omega

theorem single_sound {s : Shape} {p : Site} (ok : single s p) :
    Ready (boardAt s p) p := by
  simp only [single,Option.any_eq_true] at ok
  obtain ⟨z,found,test⟩ := ok
  obtain ⟨_,stop,paid⟩ := tryBoard_sound (j:=1) virgin (by decide) (by decide) found
  obtain ⟨h,b⟩ := test_ok (z:=z) stop paid test
  refine ⟨?_,z.e,stop.read.standard,h.resolve_right (by simp)⟩
  intro r lo hi f u a d
  simpa only [Menu.permit,Bool.not_true,Bool.false_and,Bool.or_false,
    decide_eq_true_eq] using b r lo hi f u a d

theorem batch_sound {s : Shape} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch s ps j a) : ∀ p ∈ ps, Claim s p := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,stop,fees⟩ := tryBoard_sound safe low high found
      obtain ⟨ok,rest⟩ := (Bool.and_eq_true _ _).mp done
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · obtain ⟨check,prices⟩ := test_ok (z:=z) stop fees ok
        exact ⟨prices,check.imp (barrier_of_guard stop.read.standard) And.right⟩
      · split at rest
        · exact ih (j:=1) virgin (by decide) (by decide) rest q hq
        · exact ih (j:=j+1) next (by omega) (by omega) rest q hq

theorem near_sound {s : Shape} (done : near s) :
    ∀ p ∈ direct s, Claim s p :=
  batch_sound (j:=1) virgin (by decide) (by decide) done

end Langton.Exclusion.Radius.Plus
