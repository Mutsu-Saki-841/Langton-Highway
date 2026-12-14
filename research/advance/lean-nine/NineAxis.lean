import NineLangMarker

/-! A whole axial tail forces infinitely many *initial* black sites.
The block moves by two units and never goes beyond row -3. Its first
visit to (0,-3) is black. Iterating yields an injective sequence of sites. -/
namespace Langton.Nine
open Windows Entry Thirteen Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

def segment (f : Nat → Bool) (p : Nat) : Nat → Word
  | 0 => []
  | n+1 => f p :: segment f (p+1) n

theorem observe (s : State) (f : Nat → Bool) (p n : Nat)
    (h : ∀ i, black (run i s) = f (p+i)) : see n s = segment f p n := by
  induction n generalizing s p with
  | zero => rfl
  | succ n ih =>
    rw [see,segment,show black s = f p from h 0]
    congr 1
    apply ih
    intro i
    rw [show p+1+i=p+(i+1) by omega]
    exact h (i+1)

theorem Axial.word {s : State} (h : Axial s) : Block s drift := by
  rw [Block,observe _ driftBit 0 _ (by intro i; rw [Nat.zero_add]; exact h i)]
  decide

theorem Axial.later {s : State} (h : Axial s) : Axial (run drift.length s) := by
  intro n
  rw [← run_split,h,show drift.length=24 by decide]
  unfold driftBit
  rw [show (24+n)%24=n%24 by omega]

def target (n : Nat) : Point := (0,-3-2*(n:Int))

theorem targetInj (i j : Nat) (e : target i = target j) : i=j := by
  simp [target] at e
  omega

theorem axialData :
    ending (0,0) 0 drift = ((0,-2),0) ∧
    probe (target 0) (history drift) = some true ∧
    (history drift).all (fun c => decide (-3 ≤ c.1.2)) = true := by decide

theorem forcedDrift (s : State) (h : Axial s) (n : Nat) :
    s.tape ((Frame.current s).place (target n)) = true := by
  obtain ⟨last,start,inside⟩ := axialData
  induction n generalizing s with
  | zero => exact historyFits h.word _ _ start
  | succ n ih =>
    obtain ⟨_,final,unseen⟩ := inspect _ s _ _ _ (startPose s) h.word
    rw [last] at final
    have miss : probe (target (n+1)) (history drift) = none := by
      cases e : probe (target (n+1)) (history drift) with
      | none => rfl
      | some c =>
        have small : (-3:Int) ≤ (target (n+1)).2 :=
          of_decide_eq_true (List.all_eq_true.mp inside _ (probe_mem _ _ _ e))
        simp [target] at small
        omega
    have black := ih _ h.later
    have shift : add (0,-2) (target n) = target (n+1) := by
      simp [target,add]
      omega
    rw [currentShift final,shift,unseen _ miss] at black
    exact black

theorem noFiniteDrift {s : State} (fin : FiniteInk s) (h : Axial s) : False := by
  obtain ⟨cells,cover⟩ := fin
  let atSite := fun n => (Frame.current s).place (target n)
  have incl : ∀ q, q ∈ (List.range (cells.length+1)).map atSite → q ∈ cells := by
    intro q hq
    obtain ⟨n,_,rfl⟩ := List.mem_map.mp hq
    exact cover _ (forcedDrift s h n)
  have dis : ((List.range (cells.length+1)).map atSite).Nodup :=
    List.pairwise_map.mpr (List.Pairwise.imp (fun {i j} ne e =>
        ne (targetInj i j ((Frame.current s).inj _ _ e))) List.nodup_range)
  have count := sizeBound dis incl
  simp at count
  omega

theorem marker {s : State} (fin : FiniteInk s) (leg : Entry.Nine s) :
    ∃ i, Block (run i s) mark := by
  apply Classical.byContradiction
  intro none
  have avoid : Avoid s := fun i h => none ⟨i,h⟩
  obtain ⟨i,w⟩ := avoidAxial leg avoid
  exact noFiniteDrift (finiteRun fin i) w

#print axioms forcedDrift
#print axioms marker
end Langton.Nine
