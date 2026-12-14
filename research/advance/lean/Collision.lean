import Guard

/-! A repeated visit must see the opposite colour. The six candidates
after the word-only filter each contain an explicitly specified violation. -/
namespace Langton.Guard
open Windows
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def digit (w i : Nat) : Nat := (w / 2^(92-i)) % 2

def walk (f : Nat → Nat) (d : Nat) : Nat → Point × Nat
  | 0 => ((0,0), d)
  | i+1 =>
    let a := walk f d i
    let b := turn a.2 (decide (f i = 1))
    (advance a.1 b, b)

def clash (d : Nat) (v : Nat × Nat × Nat) : Bool :=
  let f := digit v.1
  let i := v.2.1
  let j := v.2.2
  let t := fun k => (walk f d k).1
  decide (i < j ∧ j < 93 ∧ t i = t j ∧ f i = f j) &&
    (List.range j).all (fun k => decide (k ≤ i ∨ t k ≠ t i))

theorem repack : impossible.all (fun u => pack (digit u.1) 93 == u.1) = true := by decide

theorem conflict : ∀ d : Fin 4, impossible.all (clash d.val) = true := by decide

def add (p q : Point) : Point := (p.1+q.1,p.2+q.2)

theorem add_cancel (p q r : Point) : add p q = add p r ↔ q = r := by
  rcases p with ⟨a,b⟩; rcases q with ⟨c,d⟩; rcases r with ⟨e,f⟩
  simp [add]

theorem add_step (p q : Point) (d : Nat) : advance (add p q) d = add p (advance q d) := by
  unfold advance
  split <;> apply Prod.ext <;> simp [add] <;> omega

theorem bit_black (s : State) : decide (bit s = 1) = black s := by
  unfold bit
  cases black s <;> decide

theorem path (s : State) (g : Nat → Nat) (h : ∀ i, i < 93 → reads s i = g i)
    (i : Nat) (hi : i < 93) :
    (run i s).head.pos = add s.head.pos (walk g (s.head.dir%4) i).1 ∧
    (run i s).head.dir % 4 = (walk g (s.head.dir%4) i).2 := by
  induction i with
  | zero => simp [run,walk,add]
  | succ i ih =>
    obtain ⟨a,b⟩ := ih (by omega)
    have H : turn (run i s).head.dir (black (run i s)) =
             turn (walk g (s.head.dir%4) i).2 (decide (g i = 1)) := by
      rw [← h i (by omega), reads, bit_black,← b]
      simp [turn, Nat.add_mod]
    rw [run_last]
    simp only [walk,step,nextHead,H,a,add_step]
    exact ⟨True.intro,Nat.mod_mod _ _⟩

theorem distant (s : State) (p : Point) (i j : Nat) (h : i < j)
    (no : ∀ t, i < t → t < j → (run t s).head.pos ≠ p) :
    (run j s).tape p = (run (i+1) s).tape p := by
  induction j with
  | zero => omega
  | succ j ih =>
    by_cases hj : i = j
    · rw [hj]
    have other := Ne.symm (no j (by omega) (by omega))
    rw [← ih (by omega) (fun t hi ht => no t hi (by omega)), run_last]
    simp [step,flip,other]

theorem alternating (s : State) (i j : Nat) (lt : i < j)
    (atSame : (run i s).head.pos = (run j s).head.pos)
    (none : ∀ k, i < k → k < j → (run k s).head.pos ≠ (run i s).head.pos) :
    reads s i ≠ reads s j := by
  have a : black (run j s) = !(black (run i s)) := by
    unfold black
    rw [← atSame,distant s _ i j lt none,run_last]
    simp [step,flip]
  unfold reads bit
  rw [a]
  cases black (run i s) <;> decide

theorem excludes (s : State) : bad93 (pack (reads s) 93) = false := by
  rw [Bool.eq_false_iff]
  intro h
  obtain ⟨⟨w,i,j⟩,member,c⟩ := List.any_eq_true.mp h
  have packed := beq_iff_eq.mp (List.all_eq_true.mp repack _ member)
  have hread := beq_iff_eq.mp c
  have eq : ∀ t, t < 93 → reads s t = digit w t :=
    (pack_eq _ _ (fun _ => bit_bound _) (fun k => by unfold digit; omega) 93).mp
      (hread.symm.trans packed.symm)
  have bad := List.all_eq_true.mp (conflict ⟨s.head.dir%4,by omega⟩) _ member
  simp only [clash, Bool.and_eq_true,decide_eq_true_eq, List.all_eq_true,List.mem_range] at bad
  obtain ⟨⟨lt,top,hs,hh⟩,inter⟩ := bad
  have atSame : (run i s).head.pos = (run j s).head.pos := by
    rw [(path s _ eq i (by omega)).1,(path s _ eq j top).1,hs]
  have different := alternating s i j lt atSame (by
    intro k hi hk
    rw [(path s _ eq k (by omega)).1,(path s _ eq i (by omega)).1, Ne, add_cancel]
    exact (inter k hk).resolve_left (by omega))
  exact different ((eq i (by omega)).trans (hh.trans (eq j top).symm))

end Langton.Guard
