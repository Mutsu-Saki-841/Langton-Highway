import ExFastTape
import ExTerminal

/-! The end of each lane is computed exactly in signed arithmetic.
    The two distinguished bits are followed by a finite white interval
    and an infinite part outside the square, where all cells are white. -/

namespace Langton.Exclusion.Fast

def loc (p : Site) := location p.1 p.2
def limit (p : Site) (d : Nat) := min (lastAxis p.1 (vx d)) (lastAxis p.2 (vy d))

theorem either_x (d : Nat) : vx d = 2 ∨ vx d = -2 := by unfold vx; split <;> simp
theorem either_y (d : Nat) : vy d = 2 ∨ vy d = -2 := by unfold vy; split <;> simp

theorem last_iff {p : Site} (ok : fitting p.1 p.2) (d n : Nat) :
    fitting (rayPos d p n).1 (rayPos d p n).2 = true ↔ n ≤ limit p d := by
  simp only [fitting,decide_eq_true_eq] at ok
  rcases either_x d with ex | ex <;> rcases either_y d with ey | ey <;>
    simp [fitting,rayPos,limit,lastAxis,ex,ey] <;> omega

theorem next_index {q : Site} {d : Nat}
    (ok : fitting q.1 q.2) (ob : fitting (plus q (vel d)).1 (plus q (vel d)).2) :
    loc (plus q (vel d)) = nextIndex (stride d) (loc q) := by
  rcases either_x d with ex | ex <;> rcases either_y d with ey | ey <;>
    simp [fitting,loc,location,nextIndex,stride,plus,vel,ex,ey] at ok ob ⊢ <;> omega

theorem clear_inside {a : ByteArray} {t : UInt8} {n d i : Nat} {q : Site}
    (inner : ∀ j, j < n → fitting (rayPos d q (i+j)).1 (rayPos d q (i+j)).2)
    (ok : clear a t (stride d) n (loc (rayPos d q i)))
    (j : Nat) (hj : j < n) :
    probe a t (rayPos d q (i+j)) = false := by
  induction n generalizing i j with
  | zero => omega
  | succ n ih =>
    rw [clear] at ok
    split at ok
    · rename_i valid
      obtain ⟨one,more⟩ := Bool.and_eq_true _ _ |>.mp ok
      cases j with
      | zero =>
        have fill := inner 0 (by omega)
        unfold probe
        unfold loc at valid
        rw [if_pos fill,Nat.add_zero,dif_pos valid]
        exact Bool.eq_false_iff.mpr (fun e => (bne_iff_ne.mp one) (beq_iff_eq.mp e))
      | succ j =>
        have f0 := inner 0 (by omega)
        have f1 := inner 1 (by omega)
        rw [Nat.add_zero] at f0
        rw [ray_next] at f1
        rw [←next_index f0 f1,←ray_next] at more
        rw [show i+j.succ = (i+1)+j by omega]
        refine ih ?_ more j (by omega)
        intro k hk
        rw [show i+1+k = i+(k+1) by omega]
        exact inner _ (by omega)
    · contradiction

theorem white_suffix {a : ByteArray} {t : UInt8} {p : Site} {d : Nat}
    (fit : fitting p.1 p.2) (ok : clear a t (stride d) (countWhite p d) (loc (rayPos d p 2)))
    (n : Nat) : probe a t (rayPos d p (n+2)) = false := by
  by_cases inside : n+2 ≤ limit p d
  · have cv : countWhite p d = limit p d - 1 := rfl
    rw [Nat.add_comm n 2]
    refine clear_inside ?_ ok n (by omega)
    intro j hj
    exact (last_iff fit _ _).mpr (by omega)
  · have out := mt (last_iff fit d (n+2)).mp inside
    simp [probe,out]

theorem tail_sound {a : ByteArray} {t : UInt8} {p d : UInt32} (ok : tail a t p d)
    (hist : Nat) : Ready (image t a p d hist) := by
  simp only [tail,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true] at ok
  refine ⟨ok.1,?_⟩
  intro r hr n
  have e := ok.2 r hr
  simp only [lane,Bool.and_eq_true,beq_iff_eq] at e
  change probe a t (plus (cell p) (rayPos d.toNat r.1 n)) = colour r n
  have eq : plus (cell p) (rayPos d.toNat r.1 n) =
      rayPos d.toNat (plus (cell p) r.1) n := by
    simp [plus,rayPos,Int.add_assoc]
  rw [eq]
  match n with
  | 0 => rw [ray_zero]; exact e.1.1.2
  | 1 => exact e.1.2
  | n+2 => exact white_suffix e.1.1.1 (d:=d.toNat) e.2 n

end Langton.Exclusion.Fast
