import MainGuard

/-!
All finite checks are kernel reductions.  The filters need only include
every permitted suffix.  The seven collision triples consist of the length,
the binary code (earliest bit most significant), and the earlier visit.
-/
namespace Langton.Thirteen
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 60000000

def gate13 (w : Nat) : Bool := admit14 (2*w) || admit14 (2*w+1)

def grow (test : Nat → Bool) : Nat → Nat → Bool
  | 0, w => test w
  | k+1, w =>
      (!gate13 ((2*w)%8192) || grow test k (2*w)) &&
      (!gate13 ((2*w+1)%8192) || grow test k (2*w+1))

def first14 (p w : Nat) : Bool :=
  decide (w = code p 14 ∨ w = code 48 14 ∨ w = code 63 14 ∨
    w = 6678 ∨ w = 14871)

def obstructions : List (Nat × Nat × Nat) :=
  [(45, 14341915225516, 0),
   (57, 130811253022554647, 28),
   (70, 1071605784760767618693, 29),
   (81, 2194648647190052083081704, 20),
   (81, 2194648647190052175709787, 0),
   (103, 9205023599516554919078625942038, 74),
   (112, 4712972082952476118568256482324233, 19)]

def rejected (w : Nat) : Bool :=
  obstructions.any (fun v => w / 2^(112-v.1) == v.2.1)

def test112 (w : Nat) : Bool :=
  (w / 2^70 == 3992042633751) || rejected w

theorem table13 : ∀ j : Fin 104, gate13 (code j 13) = true := by decide

theorem entryCheck : ∀ j : Fin 104, grow (first14 j) 1 (code j 13) = true := by decide

theorem leftCheck : grow rejected 98 6678 = true := by decide

theorem rightCheck : grow test112 98 14871 = true := by decide

theorem prefixCode (b : Nat → Nat) (hb : ∀ j, b j ≤ 1) (n m : Nat) (le : m ≤ n) :
    pack b n / 2^(n-m) = pack b m := by
  have e := split_pack b m (n-m)
  rw [Nat.add_sub_of_le le] at e
  rw [e,Nat.mul_add_div (Nat.pow_pos (by decide : 0 < 2)),
    Nat.div_eq_of_lt (pack_bound _ (fun i => hb (m+i)) (n-m)), Nat.add_zero]

def Good (s : State) : Prop := ∀ i, atStart (run i s) 13

def Front (s : State) (n : Nat) : Prop := ∀ i, i < n → atStart (run i s) 13

theorem Good.front {s : State} (h : Good s) (n : Nat) : Front s n := fun i _ => h i

theorem Good.later {s : State} (h : Good s) (n : Nat) : Good (run n s) := by
  intro i
  rw [← run_split]
  exact h _

theorem readSmall (s : State) (i : Nat) : reads s i ≤ 1 := bit_bound _

theorem last13 {s : State} (p : Nat) (hp : 13 ≤ p)
    (h : atStart (run (p-13) s) 13) :
    gate13 (pack (reads s) p % 8192) = true := by
  obtain ⟨j,hj,H⟩ := h
  have part : pack (fun t => reads s (p-13+t)) 13 = code j 13 := by
    refine (agrees _ (fun _ => readSmall s _) j 13).mpr ?_
    intro t ht
    rw [reads,run_split]
    exact H t ht
  have z := split_pack (reads s) (p-13) 13
  rw [Nat.sub_add_cancel hp,part] at z
  have small : code j 13 < 8192 := by
    rw [← part]
    exact pack_bound _ (fun _ => readSmall s _) 13
  rw [z,show (2:Nat)^13=8192 by decide,Nat.add_comm,Nat.add_mul_mod_self_left,
      Nat.mod_eq_of_lt small]
  exact table13 ⟨j,hj⟩

theorem follows {s : State} (test : Nat → Bool) (p k : Nat)
    (hp : 13 ≤ p) (h : ∀ i, i+13 ≤ p+k → atStart (run i s) 13) (hc : grow test k (pack (reads s) p) = true) :
    test (pack (reads s) (p+k)) = true := by
  induction k generalizing p with
  | zero => exact hc
  | succ k ih =>
    rw [show p+k.succ=p+1+k by omega]
    apply ih (p+1) (by omega) (fun i hi => h i (by omega))
    have bit := last13 (p+1) (by omega) (h _ (by omega))
    rw [grow,Bool.and_eq_true] at hc
    rw [pack_succ] at bit ⊢
    have b : reads s p = 0 ∨ reads s p = 1 := by have := readSmall s p; omega
    rcases b with zero|one
    · rw [zero,Nat.add_zero] at bit ⊢
      simpa [bit] using hc.1
    · rw [one] at bit ⊢
      simpa [bit] using hc.2

theorem classifyFront {s : State} (h : Front s 100) :
    atStart s 14 ∨ pack (reads s) 14 = 6678 ∨ pack (reads s) 14 = 14871 := by
  obtain ⟨j,hj,H⟩ := h 0 (by decide)
  have e : pack (reads s) 13 = code j 13 := (agrees _ (readSmall s) j 13).mpr H
  have pass := follows (first14 j) 13 1 (by decide) (fun i hi => h i (by omega))
    (by rw [e]; exact entryCheck ⟨j,hj⟩)
  unfold first14 at pass
  rcases of_decide_eq_true pass with a|a|a|a
  · exact Or.inl ⟨j,hj,(agrees _ (readSmall s) _ _).mp a⟩
  · exact Or.inl ⟨48,by decide,(agrees _ (readSmall s) _ _).mp a⟩
  · exact Or.inl ⟨63,by decide,(agrees _ (readSmall s) _ _).mp a⟩
  · exact Or.inr a

theorem classify {s : State} (h : Good s) :
    atStart s 14 ∨ pack (reads s) 14 = 6678 ∨ pack (reads s) 14 = 14871 :=
  classifyFront (h.front 100)

end Langton.Thirteen
