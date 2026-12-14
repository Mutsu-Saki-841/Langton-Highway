import Period13

/-!
The normalized fourteen-cell witness reads 1 followed by W forever.  It
fails the thirteen-letter test at time zero and passes every twelve-letter
test.  Translation and a quarter turn normalize the initial pose.
-/
namespace Langton.Thirteen
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def intercept : List Point := (0,-1) :: cells

def before : State := ⟨⟨(0,-1),1,1⟩,fun p => intercept.contains p⟩

theorem beforeStep : Aligned (step before) (0,0) ink road := by
  refine ⟨by decide,by decide,?_⟩
  intro q inside
  have ne : q ≠ (0,-1) := by
    intro eq
    rw [eq] at inside
    exact (by decide : ¬ road (0,-1)) inside
  simp [step,before,ink,intercept,add,flip,ne]

def rho (p : Point) : Point := (-1-p.2,p.1)

theorem rhoEq (p q : Point) : rho p = rho q ↔ p = q := by
  rcases p with ⟨x,y⟩
  rcases q with ⟨u,v⟩
  simp [rho]
  omega

theorem rhoAdvance (p : Point) (d : Nat) (hd : d < 4) :
    advance (rho p) ((d+3)%4) = rho (advance p d) := by
  have four : d=0 ∨ d=1 ∨ d=2 ∨ d=3 := by omega
  rcases four with rfl|rfl|rfl|rfl <;>
    apply Prod.ext <;> simp [advance,rho] <;> omega

structure Rotate (a b : State) : Prop where
  place : b.head.pos = rho a.head.pos
  face : b.head.dir = (a.head.dir+3)%4
  tape : ∀ p, b.tape (rho p) = a.tape p

theorem rotateBlack {a b : State} (h : Rotate a b) : black b = black a := by
  rw [black,black,h.place,h.tape]

theorem rotateStep {a b : State} (h : Rotate a b) : Rotate (step a) (step b) := by
  have dir : turn b.head.dir (black b) = (turn a.head.dir (black a)+3)%4 := by
    rw [h.face,rotateBlack h]
    unfold turn
    omega
  constructor
  · simp only [step,nextHead,h.place,dir]
    exact rhoAdvance _ _ (Nat.mod_lt _ (by decide))
  · exact dir
  · intro p
    simp only [step,flip,h.place,rhoEq,h.tape]

theorem rotateReads {a b : State} (h : Rotate a b) (i : Nat) :
    reads b i = reads a i := by
  induction i generalizing a b with
  | zero => simp [reads,run,bit,rotateBlack h]
  | succ i ih => exact ih (rotateStep h)

def smallCells : List Point := intercept.map rho

def small : State := ⟨origin,fun p => smallCells.contains p⟩

theorem rotated : Rotate before small := by
  refine ⟨by decide,by decide,?_⟩
  intro p
  simp [before,small,smallCells,List.mem_map,rhoEq]

theorem smallFinite : FiniteInk small :=
  ⟨smallCells,fun _ h => List.contains_iff_mem.mp h⟩

theorem fourteenCells : smallCells.length = 14 ∧ smallCells.Nodup := by decide

theorem firstBit : reads small 0 = 1 := by decide

theorem afterOne (i : Nat) : reads small (1+i) = letter i := by
  rw [rotateReads rotated,reads,run_split]
  exact forever _ _ beforeStep i

def sampleBits (i : Nat) := if i = 0 then 1 else letter (i-1)

theorem identified (i : Nat) : reads small i = sampleBits i := by
  cases i with
  | zero => exact firstBit
  | succ i =>
    rw [Nat.add_comm i 1,afterOne,sampleBits,if_neg (by omega),show 1+i-1=i by omega]

theorem passesTwelve (i : Nat) : atStart (run i small) 12 := by
  cases i with
  | zero =>
    have ok : ∀ j : Fin 12, sampleBits j = letter (8+j.val) := by decide
    refine ⟨8,by decide,?_⟩
    intro j hj
    exact (identified j).trans (ok ⟨j,hj⟩)
  | succ i =>
    refine ⟨i%104,by omega,?_⟩
    intro j _
    rw [reads,← run_split,turnPhase]
    change reads small (i.succ+j) = _
    rw [show i.succ+j=1+(i+j) by omega,afterOne]

theorem failsThirteen : ¬ atStart small 13 := by
  rintro ⟨p,hp,H⟩
  have no : ∀ j : Fin 104, code j 13 ≠ 6925 := by decide
  have head : pack sampleBits 13 = 6925 := by decide
  have bits : ∀ i, sampleBits i ≤ 1 := fun i => by rw [← identified]; exact readSmall _ _
  exact no ⟨p,hp⟩ (((agrees sampleBits bits p 13).mpr
    (fun i hi => (identified i).symm.trans (H i hi))).symm.trans head)

def SufficientFinite (n : Nat) : Prop :=
  ∀ s : State, FiniteInk s → (∀ i, atStart (run i s) n) →
    ∃ p, p < 104 ∧ ∀ t, reads s t = letter (p+t)

theorem minimalFiniteWindow (n : Nat) : SufficientFinite n ↔ 13 ≤ n := by
  constructor
  · intro h
    apply Classical.byContradiction
    intro lt
    obtain ⟨p,hp,eq⟩ := h small smallFinite (fun i => shorter (passesTwelve i) (by omega))
    exact failsThirteen ⟨p,hp,fun i _ => eq i⟩
  · intro le s hs h
    exact finiteThirteen s hs (fun i => shorter (h i) le)

#print axioms fourteenCells
#print axioms afterOne
#print axioms passesTwelve
#print axioms failsThirteen
#print axioms minimalFiniteWindow
end Langton.Thirteen
